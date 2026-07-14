"""
认证相关Schema - 包含密码重置
"""
from pydantic import BaseModel, EmailStr, field_validator
import re


class SendCodeRequest(BaseModel):
    """发送验证码请求"""
    email: EmailStr

    @field_validator('email')
    @classmethod
    def validate_qq_email(cls, v):
        """验证是否为QQ邮箱"""
        if not v.endswith('@qq.com'):
            raise ValueError('请使用QQ邮箱注册')
        return v


class VerifyCodeRequest(BaseModel):
    """验证验证码请求"""
    email: EmailStr
    code: str

    @field_validator('code')
    @classmethod
    def validate_code(cls, v):
        """验证验证码格式"""
        if not v or len(v) != 6 or not v.isdigit():
            raise ValueError('验证码格式错误')
        return v


class ResetPasswordRequest(BaseModel):
    """重置密码请求"""
    email: EmailStr
    code: str
    new_password: str

    @field_validator('code')
    @classmethod
    def validate_code(cls, v):
        if not v or len(v) != 6 or not v.isdigit():
            raise ValueError('验证码格式错误')
        return v

    @field_validator('new_password')
    @classmethod
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('密码长度至少6位')
        return v


class SendCodeResponse(BaseModel):
    """发送验证码响应"""
    success: bool
    message: str


class VerifyCodeResponse(BaseModel):
    """验证验证码响应"""
    valid: bool
    message: str = ""


class ResetPasswordResponse(BaseModel):
    """重置密码响应"""
    success: bool
    message: str
