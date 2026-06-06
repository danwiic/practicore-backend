import resend
from src.core.config import settings

resend.api_key = settings.RESEND_API_KEY


async def send_invitation_email(
    to_email: str,
    invited_by_name: str,
    org_name: str,
    role: str,
    token: str,
):
    accept_url = f"{settings.FRONTEND_URL}/invitations/accept?token={token}"

    resend.Emails.send(
        {
            "from": "Practicore <noreply@danpirante.tech>",
            "to": to_email,
            "subject": f"You've been invited to join {org_name} on Practicore",
            "html": f"""
            <div style="font-family: sans-serif; max-width: 600px; margin: 0 auto;">
                <h2>You're invited to Practicore</h2>
                <p><strong>{invited_by_name}</strong> has invited you to join <strong>{org_name}</strong> as a <strong>{role}</strong>.</p>
                <a href="{accept_url}" style="
                    display: inline-block;
                    padding: 12px 24px;
                    background-color: #2563eb;
                    color: white;
                    text-decoration: none;
                    border-radius: 6px;
                    margin-top: 16px;
                ">Accept Invitation</a>
                <p style="margin-top: 24px; color: #6b7280; font-size: 14px;">
                    This invitation expires in 7 days. If you didn't expect this, you can ignore this email.
                </p>
                <p style="color: #6b7280; font-size: 14px;">
                    Or copy this link: {accept_url}
                </p>
            </div>
        """,
        }
    )
