# ==================================================
# WAREHOUSE / STOCK MANAGEMENT
# Stock Movement Schema & Validation
# Framework: FastAPI + Pydantic V2
# ==================================================

from datetime import datetime
from enum import Enum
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
# 1. MOVEMENT TYPE
# ==================================================

class MovementType(str, Enum):
    IN = "IN"
    OUT = "OUT"
    TRANSFER = "TRANSFER"


# ==================================================
# 2. REUSABLE VALIDATION TYPES
# ==================================================

# Jumlah barang yang dipindahkan:
# - Harus bilangan bulat
# - Minimal 1
# - Maksimal 1.000.000 per transaksi
MovementQuantity = Annotated[
    int,
    Field(
        gt=0,
        le=1_000_000,
        strict=True,
    ),
]


# Catatan transaksi:
# - Maksimal 500 karakter
MovementNotes = Annotated[
    str,
    StringConstraints(
        max_length=500,
        strip_whitespace=True,
    ),
]


# ==================================================
# 3. BASE MOVEMENT SCHEMA
# ==================================================

class StockMovementBase(BaseModel):

    product_id: UUID = Field(
        description="ID produk yang ditransaksikan",
    )

    movement_type: MovementType = Field(
        description="Jenis transaksi: IN, OUT, TRANSFER",
    )

    quantity: MovementQuantity = Field(
        description="Jumlah unit yang ditransaksikan",
        examples=[5],
    )

    source_warehouse_id: UUID | None = Field(
        default=None,
        description="Gudang asal",
    )

    destination_warehouse_id: UUID | None = Field(
        default=None,
        description="Gudang tujuan",
    )

    notes: MovementNotes | None = Field(
        default=None,
        description="Catatan tambahan transaksi",
    )

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        use_enum_values=True,
    )

    # ==============================================
    # VALIDASI CATATAN
    # ==============================================

    @field_validator("notes")
    @classmethod
    def validate_notes(cls, value):

        if value is None:
            return None

        value = value.strip()

        if value == "":
            return None

        return value

    # ==============================================
    # VALIDASI JENIS TRANSAKSI
    # ==============================================

    @model_validator(mode="after")
    def validate_movement(self):

        movement_type = self.movement_type

        source = self.source_warehouse_id
        destination = self.destination_warehouse_id

        # ------------------------------------------
        # STOCK IN
        # ------------------------------------------

        if movement_type == MovementType.IN:

            if destination is None:
                raise ValueError(
                    "Stock IN wajib memiliki gudang tujuan"
                )

            if source is not None:
                raise ValueError(
                    "Stock IN tidak boleh memiliki gudang asal"
                )

        # ------------------------------------------
        # STOCK OUT
        # ------------------------------------------

        elif movement_type == MovementType.OUT:

            if source is None:
                raise ValueError(
                    "Stock OUT wajib memiliki gudang asal"
                )

            if destination is not None:
                raise ValueError(
                    "Stock OUT tidak boleh memiliki gudang tujuan"
                )

        # ------------------------------------------
        # STOCK TRANSFER
        # ------------------------------------------

        elif movement_type == MovementType.TRANSFER:

            if source is None:
                raise ValueError(
                    "Transfer wajib memiliki gudang asal"
                )

            if destination is None:
                raise ValueError(
                    "Transfer wajib memiliki gudang tujuan"
                )

            if source == destination:
                raise ValueError(
                    "Gudang asal dan tujuan tidak boleh sama"
                )

        return self


# ==================================================
# 4. CREATE MOVEMENT SCHEMA
# ==================================================

class StockMovementCreate(StockMovementBase):
    """
    Digunakan untuk POST /movements.

    Data akan divalidasi sebelum diproses
    oleh service transaksi stok.
    """
    pass


# ==================================================
# 5. MOVEMENT RESPONSE SCHEMA
# ==================================================

class StockMovementResponse(StockMovementBase):

    id: UUID

    performed_by: UUID = Field(
        description="ID pengguna yang melakukan transaksi",
    )

    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True,
        use_enum_values=True,
    )


# ==================================================
# 6. MOVEMENT LIST RESPONSE
# ==================================================

class StockMovementListResponse(BaseModel):

    total: int = Field(
        ge=0,
        description="Jumlah total transaksi",
    )

    items: list[StockMovementResponse]

    model_config = ConfigDict(
        from_attributes=True,
    )


# ==================================================
# 7. MOVEMENT FILTER SCHEMA
# ==================================================

class StockMovementFilter(BaseModel):

    product_id: UUID | None = None

    warehouse_id: UUID | None = None

    movement_type: MovementType | None = None

    start_date: datetime | None = None

    end_date: datetime | None = None

    limit: int = Field(
        default=20,
        ge=1,
        le=100,
    )

    offset: int = Field(
        default=0,
        ge=0,
    )

    model_config = ConfigDict(
        extra="forbid",
        use_enum_values=True,
    )

    # ==============================================
    # VALIDASI RENTANG TANGGAL
    # ==============================================

    @model_validator(mode="after")
    def validate_date_range(self):

        if (
            self.start_date is not None
            and self.end_date is not None
        ):

            if self.start_date > self.end_date:
                raise ValueError(
                    "Tanggal awal tidak boleh "
                    "lebih besar dari tanggal akhir"
                )

        return self