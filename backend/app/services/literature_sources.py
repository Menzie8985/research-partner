"""真实文献 API：PubMed、arXiv、Semantic Scholar（可配置 Key）。"""
from __future__ import annotations

import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Any

import httpx

from app.config import settings
from app.schemas import LiteratureItem


def _venue(p: dict[str, Any]) -> str | None:
    v = p.get("venue")
    if isinstance(v, dict):
        return v.get("name")
    if isinstance(v, str):
        return v or None
    return None


PUBMED_ESearch = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_ESummary = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
ARXIV_API = "http://export.arxiv.org/api/query"
SS_SEARCH = "https://api.semanticscholar.org/graph/v1/paper/search"


def search_pubmed(query: str, max_results: int) -> tuple[list[LiteratureItem], str | None]:
    try:
        with httpx.Client(timeout=20.0) as client:
            r = client.get(
                PUBMED_ESearch,
                params={"db": "pubmed", "term": query, "retmax": max_results, "retmode": "json"},
            )
            r.raise_for_status()
            data = r.json()
            ids = data.get("esearchresult", {}).get("idlist", [])
            if not ids:
                return [], None
            r2 = client.get(
                PUBMED_ESummary,
                params={"db": "pubmed", "id": ",".join(ids), "retmode": "json"},
            )
            r2.raise_for_status()
            summary = r2.json().get("result", {})
        items: list[LiteratureItem] = []
        for pid in ids:
            item = summary.get(pid, {})
            authors = item.get("authors", [])
            auth_str = ", ".join(a.get("name", "") for a in authors[:5])
            if len(authors) > 5:
                auth_str += " et al."
            url = f"https://pubmed.ncbi.nlm.nih.gov/{pid}/"
            items.append(
                LiteratureItem(
                    title=item.get("title", "无标题"),
                    url=url,
                    authors=auth_str or None,
                    published=item.get("pubdate"),
                    venue=item.get("source"),
                    source="PubMed",
                    extra_id=pid,
                )
            )
        return items, None
    except Exception as e:
        return [], f"PubMed 请求失败：{e!s}"


def search_arxiv(query: str, max_results: int) -> tuple[list[LiteratureItem], str | None]:
    try:
        q = urllib.parse.quote(query.strip())
        params = urllib.parse.urlencode(
            {
                "search_query": f"all:{q}",
                "start": 0,
                "max_results": min(max_results, 30),
                "sortBy": "submittedDate",
                "sortOrder": "descending",
            }
        )
        url = f"{ARXIV_API}?{params}"
        req = urllib.request.Request(url, headers={"User-Agent": "ResearchPartnerAgent/1.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read()
        root = ET.fromstring(raw)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        items: list[LiteratureItem] = []
        for entry in root.findall("atom:entry", ns):
            title_el = entry.find("atom:title", ns)
            id_el = entry.find("atom:id", ns)
            published = entry.find("atom:published", ns)
            title = re.sub(r"\s+", " ", (title_el.text or "").strip()) if title_el is not None else ""
            link = (id_el.text or "").strip() if id_el is not None else ""
            pub = (published.text or "")[:10] if published is not None else ""
            authors = []
            for au in entry.findall("atom:author", ns):
                name = au.find("atom:name", ns)
                if name is not None and name.text:
                    authors.append(name.text.strip())
            items.append(
                LiteratureItem(
                    title=title,
                    url=link,
                    authors=", ".join(authors[:4]) or None,
                    published=pub or None,
                    venue="arXiv",
                    source="arXiv",
                    extra_id=None,
                )
            )
        return items, None
    except Exception as e:
        return [], f"arXiv 请求失败：{e!s}"


def search_semantic_scholar(query: str, max_results: int) -> tuple[list[LiteratureItem], str | None]:
    headers: dict[str, str] = {"User-Agent": "ResearchPartnerAgent/1.0"}
    if settings.semantic_scholar_api_key:
        headers["x-api-key"] = settings.semantic_scholar_api_key
    try:
        with httpx.Client(timeout=25.0) as client:
            r = client.get(
                SS_SEARCH,
                params={"query": query, "limit": min(max_results, 20), "fields": "title,url,authors,year,venue"},
                headers=headers,
            )
            if r.status_code == 429:
                return [], "Semantic Scholar 速率限制，请稍后重试或配置 API Key。"
            r.raise_for_status()
            payload = r.json()
        items: list[LiteratureItem] = []
        for p in payload.get("data") or []:
            authors = p.get("authors") or []
            auth_str = ", ".join(
                a.get("name", "") for a in authors[:5] if isinstance(a, dict)
            )
            url = p.get("url") or ""
            if not url and p.get("paperId"):
                url = f"https://www.semanticscholar.org/paper/{p['paperId']}"
            items.append(
                LiteratureItem(
                    title=p.get("title") or "无标题",
                    url=url,
                    authors=auth_str or None,
                    published=str(p.get("year") or "") or None,
                    venue=_venue(p),
                    source="Semantic Scholar",
                    extra_id=p.get("paperId"),
                )
            )
        return items, None
    except Exception as e:
        return [], f"Semantic Scholar 请求失败：{e!s}"


def search_literature(source: str, query: str, max_results: int) -> tuple[list[LiteratureItem], str | None]:
    if source == "pubmed":
        return search_pubmed(query, max_results)
    if source == "arxiv":
        return search_arxiv(query, max_results)
    if source == "semantic_scholar":
        return search_semantic_scholar(query, max_results)
    return [], "未知文献源"
