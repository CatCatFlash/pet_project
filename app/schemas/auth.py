from pydantic import BaseModel, ConfigDict, Field, field_validator


class SendCodeRequest(BaseModel):
    mobile: str = Field(min_length=11, max_length=20)

    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("mobile must be digits only.")
        return value


class LoginRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    mobile: str = Field(min_length=11, max_length=20)
    verify_code: str = Field(alias="verifyCode", min_length=4, max_length=8)

    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("mobile must be digits only.")
        return value

    @field_validator("verify_code")
    @classmethod
    def validate_verify_code(cls, value: str) -> str:
        if not value.isdigit():
            raise ValueError("verifyCode must be digits only.")
        return value


class SessionInitRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    guest_id: str = Field(alias="guestId", min_length=8, max_length=64)


class UserInfo(BaseModel):
    id: int
    mobile: str | None = None
    user_type: str = Field(alias="userType")
    guest_id: str | None = Field(default=None, alias="guestId")
    nickname: str | None = None
    avatar_url: str | None = Field(default=None, alias="avatarUrl")

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class LoginData(BaseModel):
    token: str
    user_info: UserInfo = Field(alias="userInfo")
    has_pet: bool = Field(alias="hasPet")

    model_config = ConfigDict(populate_by_name=True)


class SessionInitData(BaseModel):
    user_id: int = Field(alias="userId")
    guest_id: str = Field(alias="guestId")
    user_type: str = Field(alias="userType")
    has_pet: bool = Field(alias="hasPet")

    model_config = ConfigDict(populate_by_name=True)
