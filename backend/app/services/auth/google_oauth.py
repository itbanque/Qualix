from authlib.integrations.starlette_client import OAuth

from app.core.config import settings

oauth = OAuth()

# We'll register additional providers here in the future
oauth.register(
    name="google",
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)

oauth.register(
    name="github",
    client_id=settings.GITHUB_CLIENT_ID,
    client_secret=settings.GITHUB_CLIENT_SECRET,
    authorize_url="https://github.com/login/oauth/authorize",
    access_token_url="https://github.com/login/oauth/access_token",
    api_base_url="https://api.github.com/",
    client_kwargs={"scope": "read:user user:email"},
)


def get_provider_names() -> list[str]:
    return ["google", "github"]


def get_oauth_provider(name: str):
    if name not in get_provider_names():
        raise ValueError(f"Unsupported OAuth provider: {name}")
    return oauth.create_client(name)
