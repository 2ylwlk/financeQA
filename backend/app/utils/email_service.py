"""
邮件服务 - 使用QQ邮箱SMTP发送邮件
"""
import smtplib
import random
import string
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from typing import Optional, Dict
import logging

logger = logging.getLogger(__name__)


class EmailService:
    """邮件服务类"""

    # 验证码存储: {email: {"code": "123456", "expire_time": timestamp}}
    _verification_codes: Dict[str, Dict] = {}
    CODE_EXPIRE_SECONDS = 300  # 验证码5分钟过期

    @classmethod
    def _get_smtp_config(cls) -> dict:
        """获取SMTP配置"""
        from app.config import get_settings
        settings = get_settings()
        return {
            "smtp_server": getattr(settings, 'SMTP_SERVER', 'smtp.qq.com'),
            "smtp_port": getattr(settings, 'SMTP_PORT', 587),
            "sender_email": getattr(settings, 'SENDER_EMAIL', ''),
            "sender_password": getattr(settings, 'SMTP_PASSWORD', ''),
            "sender_name": getattr(settings, 'SENDER_NAME', '金融智学平台')
        }

    @classmethod
    def _generate_code(cls, length: int = 6) -> str:
        """生成随机验证码"""
        return ''.join(random.choices(string.digits, k=length))

    @classmethod
    def send_verification_code(cls, to_email: str) -> dict:
        """
        发送验证码到邮箱
        返回: {"success": True, "message": "发送成功"} 或 {"success": False, "message": "错误信息"}
        """
        config = cls._get_smtp_config()

        if not config["sender_email"] or not config["sender_password"]:
            logger.error("SMTP配置不完整，请检查环境变量")
            return {"success": False, "message": "邮件服务配置错误，请联系管理员"}

        # 检查是否频繁发送（60秒内只能发送一次）
        if to_email in cls._verification_codes:
            last_send_time = cls._verification_codes[to_email].get("send_time", 0)
            if time.time() - last_send_time < 60:
                remaining = 60 - int(time.time() - last_send_time)
                return {"success": False, "message": f"请 {remaining} 秒后再试"}

        code = cls._generate_code()

        # 构造邮件内容
        msg = MIMEMultipart('alternative')
        msg['From'] = config['sender_email']  # QQ邮箱SMTP要求纯邮箱地址
        msg['To'] = to_email
        msg['Subject'] = Header('【金融智学平台】密码重置验证码', 'utf-8')

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; background-color: #f5f7fa; margin: 0; padding: 20px; }}
                .container {{ max-width: 500px; margin: 0 auto; background: white; border-radius: 12px; padding: 30px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .logo {{ font-size: 24px; font-weight: bold; color: #667eea; }}
                .title {{ font-size: 20px; color: #333; margin: 20px 0; text-align: center; }}
                .code-box {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; font-size: 32px; font-weight: bold;
                           text-align: center; padding: 20px; border-radius: 8px; letter-spacing: 8px; margin: 20px 0; }}
                .tips {{ color: #666; font-size: 14px; line-height: 1.8; }}
                .warning {{ color: #f56565; font-size: 12px; margin-top: 20px; }}
                .footer {{ text-align: center; color: #999; font-size: 12px; margin-top: 30px; border-top: 1px solid #eee; padding-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <div class="logo">金融智学平台</div>
                </div>
                <div class="title">密码重置验证码</div>
                <div class="code-box">{code}</div>
                <div class="tips">
                    <p>您正在重置密码，请在 5 分钟内完成验证。</p>
                    <p>验证码有效期为 5 分钟，超时需重新获取。</p>
                </div>
                <div class="warning">
                    <p>• 请勿将验证码告知他人</p>
                    <p>• 如非本人操作，请忽略此邮件</p>
                </div>
                <div class="footer">
                    <p>此邮件由系统自动发送，请勿回复</p>
                </div>
            </div>
        </body>
        </html>
        """

        msg.attach(MIMEText(html_content, 'html', 'utf-8'))

        try:
            # 连接SMTP服务器
            server = smtplib.SMTP(config["smtp_server"], config["smtp_port"])
            server.starttls()
            server.login(config["sender_email"], config["sender_password"])
            server.sendmail(config["sender_email"], [to_email], msg.as_string())
            server.quit()

            # 存储验证码
            cls._verification_codes[to_email] = {
                "code": code,
                "expire_time": time.time() + cls.CODE_EXPIRE_SECONDS,
                "send_time": time.time()
            }
            logger.info(f"验证码已发送至: {to_email}")

            return {"success": True, "message": "验证码已发送"}

        except smtplib.SMTPException as e:
            logger.error(f"SMTP发送失败: {e}")
            return {"success": False, "message": f"邮件发送失败: {str(e)}"}
        except Exception as e:
            logger.error(f"发送验证码异常: {e}")
            return {"success": False, "message": "邮件服务异常，请稍后重试"}

    @classmethod
    def verify_code(cls, email: str, code: str) -> dict:
        """
        验证验证码是否正确
        返回: {"valid": True} 或 {"valid": False, "message": "错误信息"}
        """
        if email not in cls._verification_codes:
            return {"valid": False, "message": "请先获取验证码"}

        stored_data = cls._verification_codes[email]

        # 检查是否过期
        if time.time() > stored_data["expire_time"]:
            del cls._verification_codes[email]
            return {"valid": False, "message": "验证码已过期，请重新获取"}

        # 检查验证码
        if stored_data["code"] != code:
            return {"valid": False, "message": "验证码错误"}

        # 验证成功后删除验证码
        del cls._verification_codes[email]

        return {"valid": True}

    @classmethod
    def send_password_reset_success(cls, to_email: str) -> bool:
        """发送密码重置成功通知"""
        config = cls._get_smtp_config()

        if not config["sender_email"] or not config["sender_password"]:
            return False

        msg = MIMEMultipart('alternative')
        msg['From'] = config['sender_email']  # QQ邮箱SMTP要求纯邮箱地址
        msg['To'] = to_email
        msg['Subject'] = Header('【金融智学平台】密码重置成功', 'utf-8')

        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: 'Microsoft YaHei', Arial, sans-serif; background-color: #f5f7fa; margin: 0; padding: 20px; }}
                .container {{ max-width: 500px; margin: 0 auto; background: white; border-radius: 12px; padding: 30px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .logo {{ font-size: 24px; font-weight: bold; color: #667eea; }}
                .title {{ font-size: 20px; color: #333; margin: 20px 0; text-align: center; }}
                .success-icon {{ text-align: center; font-size: 60px; margin: 20px 0; }}
                .tips {{ color: #666; font-size: 14px; line-height: 1.8; text-align: center; }}
                .warning {{ color: #f56565; font-size: 12px; margin-top: 20px; text-align: center; }}
                .footer {{ text-align: center; color: #999; font-size: 12px; margin-top: 30px; border-top: 1px solid #eee; padding-top: 20px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <div class="logo">金融智学平台</div>
                </div>
                <div class="success-icon">✓</div>
                <div class="title">密码重置成功</div>
                <div class="tips">
                    <p>您的密码已成功重置。</p>
                    <p>请使用新密码登录您的账户。</p>
                </div>
                <div class="warning">
                    <p>如非本人操作，请立即联系管理员</p>
                </div>
                <div class="footer">
                    <p>此邮件由系统自动发送，请勿回复</p>
                </div>
            </div>
        </body>
        </html>
        """

        msg.attach(MIMEText(html_content, 'html', 'utf-8'))

        try:
            server = smtplib.SMTP(config["smtp_server"], config["smtp_port"])
            server.starttls()
            server.login(config["sender_email"], config["sender_password"])
            server.sendmail(config["sender_email"], [to_email], msg.as_string())
            server.quit()
            return True
        except Exception as e:
            logger.error(f"发送密码重置通知失败: {e}")
            return False


# 全局实例
email_service = EmailService()
