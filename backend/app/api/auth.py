from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token
from app.schemas.auth import (
    SendCodeRequest, SendCodeResponse,
    VerifyCodeRequest, VerifyCodeResponse,
    ResetPasswordRequest, ResetPasswordResponse
)
from app.api.auth_service import AuthService
from app.api.dependencies import get_current_user
from app.utils.email_service import email_service
from app.utils.security import verify_password, get_password_hash
from app.models.user import User

router = APIRouter(prefix="/auth")


@router.post("/register", response_model=UserResponse)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """用户注册"""
    user = AuthService.create_user(db, user_data)
    return user


@router.post("/login", response_model=Token)
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """用户登录"""
    token = AuthService.authenticate_user(db, login_data)
    return token


@router.get("/me", response_model=UserResponse)
def get_me(current_user = Depends(get_current_user)):
    """获取当前用户信息"""
    return current_user


@router.post("/logout")
def logout(current_user = Depends(get_current_user)):
    """用户登出"""
    # 在实际应用中，这里可以将token加入黑名单
    # 或者在Redis中删除token记录
    return {"message": "登出成功"}


# ==================== 密码重置 ====================

@router.post("/send-reset-code", response_model=SendCodeResponse)
def send_reset_code(request: SendCodeRequest, db: Session = Depends(get_db)):
    """发送密码重置验证码"""
    # 检查邮箱是否已注册
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="该邮箱尚未注册"
        )

    result = email_service.send_verification_code(request.email)
    if not result["success"]:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result["message"]
        )

    return SendCodeResponse(**result)


@router.post("/verify-reset-code", response_model=VerifyCodeResponse)
def verify_reset_code(request: VerifyCodeRequest):
    """验证密码重置验证码"""
    result = email_service.verify_code(request.email, request.code)
    if not result["valid"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result["message"]
        )

    return VerifyCodeResponse(**result)


@router.post("/reset-password", response_model=ResetPasswordResponse)
def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):
    """重置密码"""
    # 验证验证码
    verify_result = email_service.verify_code(request.email, request.code)
    if not verify_result["valid"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=verify_result["message"]
        )

    # 获取用户
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 更新密码
    user.hashed_password = get_password_hash(request.new_password)
    db.commit()

    # 发送密码重置成功通知
    email_service.send_password_reset_success(request.email)

    return ResetPasswordResponse(success=True, message="密码重置成功")
