# ==================================================
# WAREHOUSE / STOCK MANAGEMENT
# Product Schema & Validation
# Framework: FastAPI + Pydantic V2
# ==================================================

from datetime import datetime
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)


# ==================================================
# 1. REUSABLE VALIDATION TYPES
# ==================================================

# Kode produk:
# - Minimal 3 karakter
# - Maksimal 30 karakter
# - Huruf besar, angka, underscore, dan tanda minus
ProductCode = Annotated[
    str,
    StringConstraints(
        min_length=3,
        max_length=30,
        pattern=r"^[A-Z0-9_-]+$",
    ),
]


# Nama produk:
# - Minimal 2 karakter
# - Maksimal 100 karakter
ProductName = Annotated[
    str,
    StringConstraints(
        min_length=2,
        max_length=100,
    ),
]


# Harga:
# - Tidak boleh negatif
# - Maksimal 999.999.999.999,99
# - Maksimal 2 angka desimal
ProductPrice = Annotated[
    Decimal,
    Field(
        ge=0,
        max_digits=14,
        decimal_places=2,
    ),
]


# Minimum stok:
# - Bilangan bulat
# - Tidak boleh negatif
MinimumStock = Annotated[
    int,
    Field(
        ge=0,
        strict=True,
    ),
]


# ==================================================
# 2. BASE PRODUCT SCHEMA
# ==================================================

class ProductBase(BaseModel):

    product_code: ProductCode = Field(
        description="Kode unik produk",
        examples=["PRD001"],
    )

    name: ProductName = Field(
        description="Nama produk",
        examples=["Laptop Dell Latitude"],
    )

    category_id: UUID = Field(
        description="ID kategori produk",
    )

    supplier_id: UUID | None = Field(
        default=None,
        description="ID supplier produk",
    )

    unit_price: ProductPrice = Field(
        description="Harga satuan produk",
        examples=[8500000],
    )

    minimum_stock: MinimumStock = Field(
        description="Batas minimum stok produk",
        examples=[5],
    )

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    # ==============================================
    # VALIDASI KODE PRODUK
    # ==============================================

    @field_validator("product_code", mode="before")
    @classmethod
    def validate_product_code(cls, value):

        if not isinstance(value, str):
            raise ValueError(
                "Kode produk harus berupa teks"
            )

        value = value.strip().upper()

        if not value:
            raise ValueError(
                "Kode produk wajib diisi"
            )

        return value

    # ==============================================
    # VALIDASI NAMA PRODUK
    # ==============================================

    @field_validator("name")
    @classmethod
    def validate_name(cls, value):

        value = " ".join(value.split())

        if len(value) < 2:
            raise ValueError(
                "Nama produk minimal 2 karakter"
            )

        return value

    # ==============================================
    # VALIDASI HARGA
    # ==============================================

    @field_validator("unit_price")
    @classmethod
    def validate_price(cls, value):

        if not value.is_finite():
            raise ValueError(
                "Harga produk harus bernilai valid"
            )

        if value < 0:
            raise ValueError(
                "Harga produk tidak boleh negatif"
            )

        return value


# ==================================================
# 3. CREATE PRODUCT SCHEMA
# ==================================================

class ProductCreate(ProductBase):
    """
    Digunakan untuk POST /products

    Semua field wajib diisi kecuali supplier_id.
    """
    pass


# ==================================================
# 4. UPDATE PRODUCT SCHEMA
# ==================================================

class ProductUpdate(BaseModel):
    """
    Digunakan untuk PATCH /products/{id}

    Semua field opsional agar pengguna
    dapat memperbarui sebagian data.
    """

    product_code: ProductCode | None = None

    name: ProductName | None = None

    category_id: UUID | None = None

    supplier_id: UUID | None = None

    unit_price: ProductPrice | None = None

    minimum_stock: MinimumStock | None = None

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    # ==============================================
    # NORMALISASI KODE PRODUK
    # ==============================================

    @field_validator("product_code", mode="before")
    @classmethod
    def normalize_product_code(cls, value):

        if value is None:
            return value

        if not isinstance(value, str):
            raise ValueError(
                "Kode produk harus berupa teks"
            )

        return value.strip().upper()

    # ==============================================
    # NORMALISASI NAMA PRODUK
    # ==============================================

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value):

        if value is None:
            return value

        return " ".join(value.split())

    # ==============================================
    # VALIDASI FIELD UPDATE
    # ==============================================

    @model_validator(mode="after")
    def validate_update(self):

        if not self.model_fields_set:
            raise ValueError(
                "Minimal satu field harus diperbarui"
            )

        required_fields = {
            "product_code",
            "name",
            "category_id",
            "unit_price",
            "minimum_stock",
        }

        for field_name in required_fields:

            if (
                field_name in self.model_fields_set
                and getattr(self, field_name) is None
            ):
                raise ValueError(
                    f"{field_name} tidak boleh null"
                )

        return self


# ==================================================
# 5. PRODUCT RESPONSE SCHEMA
# ==================================================

class ProductResponse(ProductBase):
    """
    Digunakan untuk respons GET /products
    dan GET /products/{id}
    """

    id: UUID

    created_at: datetime | None = None

    updated_at: datetime | None = None

    model_config = ConfigDict(
        from_attributes=True,
        extra="ignore",
    )


# ==================================================
# 6. PRODUCT LIST RESPONSE
# ==================================================

class ProductListResponse(BaseModel):

    total: int = Field(
        ge=0,
        description="Total produk",
    )

    items: list[ProductResponse]

    model_config = ConfigDict(
        from_attributes=True,
    )