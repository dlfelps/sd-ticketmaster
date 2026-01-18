from datetime import datetime, timedelta
from uuid import UUID
from jose import jwt
import bcrypt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..config import get_settings
from ..models import User
from ..schemas import UserCreate, UserResponse, TokenResponse

settings = get_settings()


class AuthService:
    @staticmethod
    def hash_password(password: str) -> str:
        # bcrypt has a 72-byte limit, truncate if necessary
        password_bytes = password.encode('utf-8')[:72]
        return bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode('utf-8')

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        # bcrypt has a 72-byte limit, truncate if necessary
        password_bytes = plain_password.encode('utf-8')[:72]
        return bcrypt.checkpw(password_bytes, hashed_password.encode('utf-8'))

    @staticmethod
    def create_access_token(user_id: UUID) -> str:
        expire = datetime.utcnow() + timedelta(hours=settings.jwt_expiry_hours)
        to_encode = {"sub": str(user_id), "exp": expire}
        return jwt.encode(to_encode, settings.jwt_secret, algorithm="HS256")

    @staticmethod
    def decode_token(token: str) -> dict | None:
        try:
            payload = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
            return payload
        except jwt.JWTError:
            return None

    async def register(self, db: AsyncSession, user_data: UserCreate) -> TokenResponse:
        # Check if user exists
        result = await db.execute(select(User).where(User.email == user_data.email))
        if result.scalar_one_or_none():
            raise ValueError("Email already registered")

        # Create user
        user = User(
            email=user_data.email,
            password_hash=self.hash_password(user_data.password),
            name=user_data.name
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

        # Generate token
        token = self.create_access_token(user.id)
        return TokenResponse(
            access_token=token,
            user=UserResponse.model_validate(user)
        )

    async def login(self, db: AsyncSession, email: str, password: str) -> TokenResponse:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user or not self.verify_password(password, user.password_hash):
            raise ValueError("Invalid email or password")

        token = self.create_access_token(user.id)
        return TokenResponse(
            access_token=token,
            user=UserResponse.model_validate(user)
        )

    async def get_user_by_id(self, db: AsyncSession, user_id: UUID) -> User | None:
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()
