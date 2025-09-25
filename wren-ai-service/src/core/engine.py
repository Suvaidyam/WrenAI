import logging
import re
from abc import ABCMeta, abstractmethod
from typing import Any, Dict, Optional, Tuple

import aiohttp
import sqlglot
from pydantic import BaseModel

logger = logging.getLogger("wren-ai-service")


class EngineConfig(BaseModel):
    provider: str = "wren_ui"
    config: dict = {}

class Engine(metaclass=ABCMeta):
    @abstractmethod
    async def execute_sql(
        self,
        sql: str,
        session: aiohttp.ClientSession,
        dry_run: bool = True,
        **kwargs,
    ) -> Tuple[bool, Optional[Dict[str, Any]]]:
        ...


def clean_generation_result(result: str) -> str:
    def _normalize_whitespace(s: str) -> str:
        return re.sub(r"\s+", " ", s).strip()

    return (
        _normalize_whitespace(result)
        .replace("```sql", "")
        .replace("```json", "")
        .replace('"""', "")
        .replace("'''", "")
        .replace("```", "")
        .replace(";", "")
    )


def remove_limit_statement(sql: str) -> str:
    pattern = r"\s*LIMIT\s+\d+(\s*;?\s*--.*|\s*;?\s*)$"
    modified_sql = re.sub(pattern, "", sql, flags=re.IGNORECASE)

    return modified_sql


def add_quotes(sql: str) -> Tuple[str, str]:
    try:
        quoted_sql = sqlglot.transpile(
            sql,
            read=None,
            identify=True,
            normalize=True,
            error_level=sqlglot.ErrorLevel.RAISE,
            unsupported_level=sqlglot.ErrorLevel.RAISE,
        )[0]
    except Exception as e:
        logger.exception(f"Error in sqlglot.transpile to {sql}: {e}")

        return "", str(e)

    return quoted_sql, ""

# def add_quotes(sql: str) -> Tuple[str, str]:
#     try:
#         quoted_sql = sqlglot.transpile(
#             sql,
#             read="mysql",
#             identify=True,
#             normalize=False,   # don’t auto-normalize
#             pretty=True,
#             error_level=sqlglot.ErrorLevel.RAISE,
#             unsupported_level=sqlglot.ErrorLevel.RAISE,
#             quote="`",
#         )[0]

#         # 🚨 Fix Frappe DocType table names
#         # Convert backticked identifiers like `frappe_tabRFPInvitation` or `frappe_tabRFP_Invitation`
#         # into the correctly spaced DocType table name: `tabRFP Invitation`
#         # This replacement only targets the table token (not the schema), e.g. `frappe`.`...`
#         def _fix_frappe_doctype(m: re.Match) -> str:
#             # m.group(1) is the portion after 'frappe_tab' inside the backticks
#             rest = m.group(1)
#             # Replace underscores with spaces first
#             name = rest.replace("_", " ")
#             # Insert space between acronyms and Capitalized words: RFPInvitation -> RFP Invitation
#             name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", name)
#             # Insert space between lowercase to Uppercase: appTable -> app Table
#             name = re.sub(r"([a-z])([A-Z])", r"\1 \2", name)
#             return f"`tab{name}`"

#         quoted_sql = re.sub(r"`frappe_tab([^`]+)`", _fix_frappe_doctype, quoted_sql)

#         # Also handle cases where identifiers were not quoted by the input and survived through
#         # as frappe.frappe_tabRFPInvitation or frappe.frappe_tabRFP_Invitation
#         def _fix_unquoted_frappe_doctype(m: re.Match) -> str:
#             rest = m.group(1)
#             name = rest.replace("_", " ")
#             name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", name)
#             name = re.sub(r"([a-z])([A-Z])", r"\1 \2", name)
#             return "`frappe`.`tab" + name + "`"

#         quoted_sql = re.sub(r"\bfrappe\.frappe_tab([A-Za-z0-9_]+)\b", _fix_unquoted_frappe_doctype, quoted_sql)

#         # And finally handle completely unqualified names like frappe_tabRFPInvitation
#         def _fix_unqualified_doctype(m: re.Match) -> str:
#             rest = m.group(1)
#             name = rest.replace("_", " ")
#             name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", name)
#             name = re.sub(r"([a-z])([A-Z])", r"\1 \2", name)
#             return "`frappe`.`tab" + name + "`"

#         quoted_sql = re.sub(r"\bfrappe_tab([A-Za-z0-9_]+)\b", _fix_unqualified_doctype, quoted_sql)

#     except Exception as e:
#         logger.exception(f"Error in sqlglot.transpile to {sql}: {e}")
#         return "", str(e)

#     return quoted_sql, ""