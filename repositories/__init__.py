"""
Repository Layer — Abstração para acesso a dados.

A aplicação depende da interface VehicleRepository, não de um banco específico.
Isso permite usar InMemoryVehicleRepository nos testes/TDD e
PostgresVehicleRepository em produção/Render, respeitando DIP e OCP do SOLID.
"""

import os
import time
from typing import Dict, List, Optional

from domain.builder import Veiculo


class VehicleRepository:
    """Interface de repositório de veículos."""

    def listar_todos(self) -> List[Dict]:
        raise NotImplementedError

    def obter_por_id(self, veiculo_id: str) -> Optional[Dict]:
        raise NotImplementedError

    def salvar(self, veiculo: Veiculo) -> Dict:
        raise NotImplementedError

    def remover(self, veiculo_id: str) -> bool:
        raise NotImplementedError

    def popular_inicial(self, veiculos: List[Dict]) -> None:
        raise NotImplementedError


class InMemoryVehicleRepository(VehicleRepository):
    """
    Repositório em memória.

    Usado nos testes unitários e BDD para manter os testes rápidos,
    isolados e sem dependência de infraestrutura externa.
    """

    def __init__(self):
        self._estoque: List[Dict] = []
        self._counter = 0

    def listar_todos(self) -> List[Dict]:
        return list(self._estoque)

    def obter_por_id(self, veiculo_id: str) -> Optional[Dict]:
        for veiculo in self._estoque:
            if str(veiculo.get("id")) == str(veiculo_id):
                return veiculo
        return None

    def salvar(self, veiculo: Veiculo) -> Dict:
        v_dict = veiculo.to_dict()
        self._counter += 1
        v_dict["id"] = str(self._counter)
        self._estoque.append(v_dict)
        return v_dict

    def remover(self, veiculo_id: str) -> bool:
        for indice, veiculo in enumerate(self._estoque):
            if str(veiculo.get("id")) == str(veiculo_id):
                self._estoque.pop(indice)
                return True
        return False

    def popular_inicial(self, veiculos: List[Dict]) -> None:
        if self._estoque:
            return
        for veiculo in veiculos:
            self._estoque.append(dict(veiculo))
            self._counter = max(self._counter, int(veiculo.get("id", 0)))


class PostgresVehicleRepository(VehicleRepository):
    """
    Repositório PostgreSQL.

    Compatível com Render, Railway, Docker Compose e qualquer ambiente que
    forneça a variável DATABASE_URL no formato postgres:// ou postgresql://.
    """

    def __init__(self, database_url: Optional[str] = None):
        self.database_url = database_url or os.getenv("DATABASE_URL")
        if not self.database_url:
            raise ValueError("DATABASE_URL não foi configurada.")
        self._inicializar_schema_com_retry()

    def _connect(self):
        import psycopg
        return psycopg.connect(self.database_url)

    def _inicializar_schema_com_retry(self, tentativas: int = 10) -> None:
        ultimo_erro = None
        for _ in range(tentativas):
            try:
                self._inicializar_schema()
                return
            except Exception as erro:  # pragma: no cover - depende do container do banco
                ultimo_erro = erro
                time.sleep(1)
        raise ultimo_erro

    def _inicializar_schema(self) -> None:
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    """
                    CREATE TABLE IF NOT EXISTS veiculos (
                        id SERIAL PRIMARY KEY,
                        marca VARCHAR(80) NOT NULL,
                        modelo VARCHAR(120) NOT NULL,
                        ano INTEGER NOT NULL,
                        cor VARCHAR(60),
                        combustivel VARCHAR(60),
                        cambio VARCHAR(60),
                        quilometragem INTEGER DEFAULT 0,
                        preco NUMERIC(12, 2) NOT NULL,
                        opcionais JSONB DEFAULT '[]'::jsonb,
                        descricao TEXT DEFAULT ''
                    );
                    """
                )

    @staticmethod
    def _formatar(row: Dict) -> Dict:
        return {
            "id": str(row["id"]),
            "marca": row["marca"],
            "modelo": row["modelo"],
            "ano": int(row["ano"]),
            "cor": row.get("cor"),
            "combustivel": row.get("combustivel"),
            "cambio": row.get("cambio"),
            "quilometragem": int(row.get("quilometragem") or 0),
            "preco": float(row["preco"]),
            "opcionais": row.get("opcionais") or [],
            "descricao": row.get("descricao") or "",
        }

    def listar_todos(self) -> List[Dict]:
        from psycopg.rows import dict_row
        with self._connect() as conn:
            with conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute("SELECT * FROM veiculos ORDER BY id;")
                return [self._formatar(row) for row in cursor.fetchall()]

    def obter_por_id(self, veiculo_id: str) -> Optional[Dict]:
        from psycopg.rows import dict_row
        with self._connect() as conn:
            with conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute("SELECT * FROM veiculos WHERE id = %s;", (veiculo_id,))
                row = cursor.fetchone()
                return self._formatar(row) if row else None

    def salvar(self, veiculo: Veiculo) -> Dict:
        from psycopg.rows import dict_row
        from psycopg.types.json import Jsonb
        v = veiculo.to_dict()
        with self._connect() as conn:
            with conn.cursor(row_factory=dict_row) as cursor:
                cursor.execute(
                    """
                    INSERT INTO veiculos
                    (marca, modelo, ano, cor, combustivel, cambio, quilometragem, preco, opcionais, descricao)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING *;
                    """,
                    (
                        v["marca"], v["modelo"], v["ano"], v["cor"],
                        v["combustivel"], v["cambio"], v["quilometragem"],
                        v["preco"], Jsonb(v["opcionais"]), v["descricao"],
                    ),
                )
                return self._formatar(cursor.fetchone())

    def remover(self, veiculo_id: str) -> bool:
        with self._connect() as conn:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM veiculos WHERE id = %s;", (veiculo_id,))
                return cursor.rowcount > 0

    def popular_inicial(self, veiculos: List[Dict]) -> None:
        if self.listar_todos():
            return
        from psycopg.types.json import Jsonb
        with self._connect() as conn:
            with conn.cursor() as cursor:
                for veiculo in veiculos:
                    cursor.execute(
                        """
                        INSERT INTO veiculos
                        (id, marca, modelo, ano, cor, combustivel, cambio, quilometragem, preco, opcionais, descricao)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (id) DO NOTHING;
                        """,
                        (
                            int(veiculo["id"]), veiculo["marca"], veiculo["modelo"],
                            int(veiculo["ano"]), veiculo.get("cor"), veiculo.get("combustivel"),
                            veiculo.get("cambio"), int(veiculo.get("quilometragem") or 0),
                            float(veiculo["preco"]), Jsonb(veiculo.get("opcionais") or []),
                            veiculo.get("descricao") or "",
                        ),
                    )
                cursor.execute(
                    "SELECT setval(pg_get_serial_sequence('veiculos', 'id'), COALESCE(MAX(id), 1)) FROM veiculos;"
                )


def criar_repositorio() -> VehicleRepository:
    """
    Factory Method simples para escolher o repositório pelo ambiente.

    - DATABASE_URL configurada: PostgreSQL.
    - Sem DATABASE_URL: memória, útil para execução rápida e testes.
    """
    if os.getenv("DATABASE_URL"):
        return PostgresVehicleRepository()
    return InMemoryVehicleRepository()
