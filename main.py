"""REST API Catatan Pengeluaran Harian (CRUD berbasis OOP)."""
import sqlite3
from abc import ABC, abstractmethod
from contextlib import closing
from datetime import date
from enum import Enum

from fastapi import APIRouter, FastAPI, HTTPException
from pydantic import BaseModel, Field


class Kategori(str, Enum):
    MAKANAN = "makanan"
    TRANSPORTASI = "transportasi"
    TAGIHAN = "tagihan"
    HIBURAN = "hiburan"
    LAINNYA = "lainnya"


class PengeluaranInput(BaseModel):
    """Data yang dikirim pengguna (sekaligus validasi)."""
    nama: str = Field(min_length=1, examples=["Nasi goreng"])
    kategori: Kategori
    jumlah: int = Field(gt=0, examples=[15000])
    tanggal: date = Field(default_factory=date.today)


class Pengeluaran(PengeluaranInput):
    """Inheritance: mewarisi PengeluaranInput, ditambah id."""
    id: int


class Repository(ABC):
    """Abstraction: kontrak operasi CRUD."""

    @abstractmethod
    def tambah(self, data: PengeluaranInput) -> Pengeluaran: ...

    @abstractmethod
    def semua(self) -> list[Pengeluaran]: ...

    @abstractmethod
    def cari(self, id: int) -> Pengeluaran | None: ...

    @abstractmethod
    def ubah(self, id: int, data: PengeluaranInput) -> Pengeluaran | None: ...

    @abstractmethod
    def hapus(self, id: int) -> bool: ...


class SQLiteRepository(Repository):
    """Polymorphism: implementasi Repository memakai SQLite."""

    def __init__(self, path: str = "pengeluaran.db"):
        self.__path = path  # Encapsulation: atribut private
        self.__jalankan(
            "CREATE TABLE IF NOT EXISTS pengeluaran ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, nama TEXT, "
            "kategori TEXT, jumlah INTEGER, tanggal TEXT)"
        )

    def __jalankan(self, sql: str, params: tuple = ()):
        with closing(sqlite3.connect(self.__path)) as db, db:
            db.row_factory = sqlite3.Row
            cursor = db.execute(sql, params)
            return cursor.fetchall(), cursor.lastrowid, cursor.rowcount

    @staticmethod
    def __nilai(d: PengeluaranInput) -> tuple:
        return d.nama, d.kategori.value, d.jumlah, d.tanggal.isoformat()

    def tambah(self, data):
        _, id_baru, _ = self.__jalankan(
            "INSERT INTO pengeluaran (nama, kategori, jumlah, tanggal) "
            "VALUES (?, ?, ?, ?)", self.__nilai(data))
        return self.cari(id_baru)

    def semua(self):
        rows, _, _ = self.__jalankan("SELECT * FROM pengeluaran ORDER BY id")
        return [Pengeluaran(**dict(r)) for r in rows]

    def cari(self, id):
        rows, _, _ = self.__jalankan(
            "SELECT * FROM pengeluaran WHERE id = ?", (id,))
        return Pengeluaran(**dict(rows[0])) if rows else None

    def ubah(self, id, data):
        _, _, jumlah_baris = self.__jalankan(
            "UPDATE pengeluaran SET nama=?, kategori=?, jumlah=?, tanggal=? "
            "WHERE id=?", self.__nilai(data) + (id,))
        return self.cari(id) if jumlah_baris else None

    def hapus(self, id):
        _, _, jumlah_baris = self.__jalankan(
            "DELETE FROM pengeluaran WHERE id = ?", (id,))
        return jumlah_baris > 0


class PengeluaranAPI:
    """Menghubungkan endpoint HTTP dengan Repository."""

    def __init__(self, repo: Repository):
        self.repo = repo
        self.router = APIRouter(prefix="/pengeluaran", tags=["Pengeluaran"])
        r = self.router
        r.add_api_route("", self.create, methods=["POST"], status_code=201)
        r.add_api_route("", self.read_all, methods=["GET"])
        r.add_api_route("/{id}", self.read_one, methods=["GET"])
        r.add_api_route("/{id}", self.update, methods=["PUT"])
        r.add_api_route("/{id}", self.delete, methods=["DELETE"])

    @staticmethod
    def _pastikan_ada(hasil):
        if not hasil:
            raise HTTPException(404, "Data tidak ditemukan")
        return hasil

    def create(self, data: PengeluaranInput) -> Pengeluaran:
        return self.repo.tambah(data)

    def read_all(self) -> list[Pengeluaran]:
        return self.repo.semua()

    def read_one(self, id: int) -> Pengeluaran:
        return self._pastikan_ada(self.repo.cari(id))

    def update(self, id: int, data: PengeluaranInput) -> Pengeluaran:
        return self._pastikan_ada(self.repo.ubah(id, data))

    def delete(self, id: int) -> dict:
        self._pastikan_ada(self.repo.hapus(id))
        return {"pesan": "Data berhasil dihapus"}


app = FastAPI(title="API Catatan Pengeluaran Harian")
app.include_router(PengeluaranAPI(SQLiteRepository()).router)
