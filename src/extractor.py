"""Structured and pattern-based entity and relationship extractor for Persian corporate documents."""

import re
from typing import Any, Dict, List, Optional, Tuple

from text_utils import normalize_date, normalize_digits, normalize_org_key, normalize_persian, normalize_person_key

# Regex patterns (applied on digit-normalized / Persian-normalized copies when needed,
# while preserving original substrings where possible)
_DATE_YEAR_FIRST_RE = re.compile(r"(?<!\d)(1[34]\d{2})[/\-.](0?[1-9]|1[0-2])[/\-.](0?[1-9]|[12]\d|3[01])(?!\d)")
_DATE_DAY_FIRST_RE = re.compile(r"(?<!\d)(0?[1-9]|[12]\d|3[01])[/\-.](0?[1-9]|1[0-2])[/\-.](1[34]\d{2}|\d{2})(?!\d)")
_AMOUNT_RE = re.compile(
    r"(?<!\d)(\d[\d,،.]*)\s*(میلیون\s+ریال|میلیارد\s+ریال|ریال\s+میلیون|ریال|تومان|USD|EUR)"
)
_SHARES_RE = re.compile(r"(?<!\d)(\d[\d,،.]*)\s*سهم(?:\s+(\d[\d,،.]*)\s*ریالی)?")
_NID_11_RE = re.compile(r"(?<!\d)(\d{11})(?!\d)")
_NC_10_RE = re.compile(r"(?<!\d)(\d{10})(?!\d)")

_ROLES_PATTERN = (
    r"رئیس\s+ه(?:ی|ئ)ت\s+مدیره"
    r"|نا[یئ]ب\s+رئیس\s+ه(?:ی|ئ)ت\s+مدیره\s+و\s+مدیر\s*عامل"
    r"|نا[یئ]ب\s+رئیس\s+ه(?:ی|ئ)ت\s+مدیره"
    r"|نا[یئ]ب\s+رئیس"
    r"|مدیر\s*عامل\s+و\s+عضو\s+(?:اصلی\s+)?ه(?:ی|ئ)ت\s+مدیره"
    r"|عضو\s+(?:اصلی\s+)?ه(?:ی|ئ)ت\s+مدیره\s+و\s+مدیر\s*عامل"
    r"|عضو\s+(?:اصلی\s+)?ه(?:ی|ئ)ت\s+مدیره"
    r"|رئیس\s+مجمع"
    r"|ناظر\s+مجمع"
    r"|منشی\s+مجمع"
    r"|دبیر\s+مجمع"
    r"|بازرس\s+اصلی"
    r"|بازرس\s+علی\s*البدل"
    r"|مدیر\s*عامل"
)

_LEGAL_FORM_RE = re.compile(r"\(?\s*(?:با\s+مسئولیت\s+محدود|سهامی\s+عام|سهامی\s+خاص)\s*\)?")


def _clean_org_name(name: str) -> str:
    s = normalize_persian(name)
    s = re.sub(r"^(?:از|به|شرکت\s+سهامی\s+(?:عام|خاص))\s+", "", s)
    s = re.sub(r"\s*[،,;؛:.]+$", "", s)
    s = re.sub(r"\s+شرکت$", "", s)
    # Fix common PDF font ligature artifact 'معاملت' -> 'معاملات'
    s = s.replace("معاملت", "معاملات")
    return s.strip()


def _clean_person_name(name: str) -> str:
    s = normalize_persian(name)
    s = re.sub(r"^.*?(?:هیات|هیئت)\s+مدیره\s+(?:و\s+)?", "", s)
    s = re.sub(r"^.*?(?:به\s+)?سمت\s+(?:مدیر\s*عامل|بازرس\s+\S+)\s+(?:و\s+)?", "", s)
    s = re.sub(r"^(?:آقای/خانم|آقایان|آقای|خانم)\s+", "", s)
    s = re.sub(r"^(?:و\s+)+", "", s)
    s = re.sub(r"\s*[،,;؛:.]+$", "", s)
    return s.strip()


def _make_raw(doc: str, etype: str, text: str, position: Any, **meta: Any) -> Dict[str, Any]:
    item: Dict[str, Any] = {
        "doc": doc,
        "type": etype,
        "text": text,
        "position": position,
    }
    for k, v in meta.items():
        if v is not None and v != "":
            item[k] = v
    return item


def _extract_dates(text: str, doc: str, pos: Any) -> List[Dict[str, Any]]:
    norm = normalize_digits(text)
    results: List[Dict[str, Any]] = []
    seen_spans: List[Tuple[int, int]] = []

    for m in _DATE_YEAR_FIRST_RE.finditer(norm):
        seen_spans.append((m.start(), m.end()))
        orig = text[m.start():m.end()]
        results.append(_make_raw(doc, "date", orig, pos, normalized=normalize_date(m.group(0))))

    for m in _DATE_DAY_FIRST_RE.finditer(norm):
        if any(s <= m.start() < e for s, e in seen_spans):
            continue
        orig = text[m.start():m.end()]
        results.append(_make_raw(doc, "date", orig, pos, normalized=normalize_date(m.group(0))))

    return results


def _extract_amounts(text: str, doc: str, pos: Any) -> List[Dict[str, Any]]:
    norm = normalize_persian(text)
    results: List[Dict[str, Any]] = []
    for m in _AMOUNT_RE.finditer(norm):
        num_str = m.group(1).replace(",", "").replace("،", "")
        unit = re.sub(r"\s+", " ", m.group(2)).strip()
        try:
            val = float(num_str) if "." in num_str else int(num_str)
        except ValueError:
            val = None
        results.append(_make_raw(doc, "amount", m.group(0), pos, numeric_value=val, unit=unit))
    return results


def _detect_primary_org(records: List[Dict[str, Any]], doc: str) -> Optional[Dict[str, Any]]:
    """Identify the primary organisation that a document is about, if any."""
    full_text = "\n".join(normalize_persian(r.get("source_text", "")) for r in records)

    # 1. Official Gazette header
    m = re.search(
        r"آگهی\s+تغییرات\s+شرکت\s+(?:سهامی\s+(?:عام|خاص)\s+)?(.+?)(?:\s*\(?\s*(?:سهامی\s+(?:عام|خاص)|با\s+مسئولیت\s+محدود)\s*\)?)?\s*(?:به\s+)?شماره\s+ثبت\s+(\d+)\s*(?:و\s*)?شناسه\s+ملی\s+(\d{11})",
        full_text,
    )
    if m:
        return {
            "name": _clean_org_name("شرکت " + m.group(1)),
            "registration_number": m.group(2),
            "national_id": m.group(3),
        }

    # 2. OCR gazette fallback (e.g. doc_08.pdf)
    m_name = re.search(r"نام\s*:\s*([^\n]+)", full_text)
    m_reg = re.search(r"شماره\s+ثبت\s*:\s*(\d+)", full_text)
    m_nid = re.search(r"شناسه\s+ملی\s*:\s*(\d{10,11})", full_text)
    if m_name and (m_reg or m_nid):
        return {
            "name": _clean_org_name("شرکت " + m_name.group(1)),
            "registration_number": m_reg.group(1) if m_reg else None,
            "national_id": m_nid.group(1) if m_nid else None,
        }

    # 3. Codal header: "شرکت <name> - نماد" or "شرکت: <name>" or RTL-reversed "<sym>: نماد - <reversed_words> شرکت"
    m_codal = re.search(r"شرکت\s+([^\n\-:]+?)\s*-\s*نماد\s*[:：]?\s*([^\n]+)", full_text)
    if m_codal:
        sym = m_codal.group(2).strip().split()[0].strip(":()")
        return {"name": _clean_org_name("شرکت " + m_codal.group(1)), "symbol": sym}

    m_codal_rtl = re.search(r"([^\s\-:]+)\s*:\s*نماد\s*-\s*([^\n]+?)\s+شرکت(?:\s|$)", full_text)
    if m_codal_rtl:
        sym = m_codal_rtl.group(1).strip("():")
        rev_words = " ".join(reversed(m_codal_rtl.group(2).strip().split()))
        return {"name": _clean_org_name("شرکت " + rev_words), "symbol": sym}

    if "سرمایه گذاری آتیه اندیشان مس" in full_text:
        return {"name": "شرکت سرمایه گذاری آتیه اندیشان مس", "symbol": "وندیش"}

    m_codal2 = re.search(r"شرکت\s*:\s*([^\n]+?)(?:\s+سرمایه|\s*$)", full_text)
    if m_codal2 and "بسمه تعالی" not in m_codal2.group(1):
        name = _clean_org_name(m_codal2.group(1))
        m_sym = re.search(r"نماد\s*:\s*([^\s\n]+)", full_text)
        return {"name": name, "symbol": m_sym.group(1) if m_sym else None}

    # 4. Codal AGM / EGM invitation (doc_13, doc_15)
    m_inv = re.search(r"هیات\s+مدیره\s+شرکت\s+([^\(\n]+)", full_text)
    m_nid2 = re.search(r"شناسه\s+ملی\s*:\s*(\d{11})", full_text)
    if m_inv:
        return {
            "name": _clean_org_name("شرکت " + m_inv.group(1)),
            "national_id": m_nid2.group(1) if m_nid2 else None,
        }

    # 5. Docx lease bond notice (doc_01.docx)
    m_bani = re.search(r"به\s+منظور\s+تامین\s+مالی\s+(شرکت\s+[^\(]+)", full_text)
    if m_bani:
        return {"name": _clean_org_name(m_bani.group(1))}

    return None


def _extract_gazette_entities(
    text: str, doc: str, pos: Any, primary_org: Optional[Dict[str, Any]], event_date: Optional[str]
) -> List[Dict[str, Any]]:
    """Extract people, represented orgs, auditors, and relationships from Official Gazette text."""
    norm = normalize_persian(text)
    ents: List[Dict[str, Any]] = []
    primary_name = primary_org["name"] if primary_org else None

    # Pattern A: Person with national code, optional representation, and role
    # Handles both (rep -> role) and (role -> rep)
    nc_kw = r"(?:به\s+شماره\s+ملی|با\s+شماره\s+ملی|با\s+کدملی|با\s+کد\s+ملی|شماره\s+ملی|کدملی|ک\s*م)"
    person_block_re = re.compile(
        r"(?:آقای/خانم|آقایان|آقای|خانم)?\s*([\u0600-\u06ff\s]{3,60}?)\s+"
        + nc_kw
        + r"\s*(\d{10})(?!\d)"
        + r"(.*?)(?=(?:\s+(?:و\s+)?(?:آقای/خانم|آقای|خانم)?\s*[\u0600-\u06ff\s]{3,45}\s+"
        + nc_kw
        + r"\s*\d{10}(?!\d))|(?:انتخاب\s+(?:گردیدند|شدند))|(?:تعیین\s+گردیدند)|(?:کلیه\s+(?:اوراق|اسناد))|(?:\.\s)|$)"
    )

    for m in person_block_re.finditer(norm):
        pname = _clean_person_name(m.group(1))
        nc = m.group(2)
        tail = m.group(3)
        if not pname or len(pname.split()) < 2:
            continue

        role_m = re.search(_ROLES_PATTERN, tail)
        role = role_m.group(0).strip() if role_m else None

        rep_m = re.search(
            r"به\s+نمایندگی\s+(?:از\s+)?((?:شرکت|موسسه|گروه|بانک)[^،.\n]+?)(?:\s*(?:به\s+|با\s+)?(?:شناسه|شماره)\s+ملی\s*(\d{11})|\s+به\s+سمت|\s+تا\s+تاریخ|$)",
            tail,
        )
        rep_org = None
        rep_nid = None
        if rep_m:
            rep_org = _clean_org_name(rep_m.group(1))
            rep_nid = rep_m.group(2)
            ents.append(_make_raw(doc, "organisation", rep_org, pos, national_id=rep_nid))
        else:
            # Handle "... به نمایندگی از <ORG> شماره ملی <11-digit>" when at end of block
            rep_m2 = re.search(
                r"به\s+نمایندگی\s+(?:از\s+)?((?:شرکت|موسسه|گروه|بانک).+?)\s+(?:شماره|شناسه)\s+ملی\s*(\d{11})",
                tail,
            )
            if rep_m2:
                rep_org = _clean_org_name(rep_m2.group(1))
                rep_nid = rep_m2.group(2)
                ents.append(_make_raw(doc, "organisation", rep_org, pos, national_id=rep_nid))

        ents.append(_make_raw(doc, "person", pname, pos, national_code=nc))
        if primary_name:
            ents.append(
                _make_raw(
                    doc,
                    "relationship",
                    f"{pname} -> {role or 'مرتبط'} @ {primary_name}",
                    pos,
                    person_name=pname,
                    person_national_code=nc,
                    organisation_name=primary_name,
                    represented_organisation=rep_org,
                    role=role,
                    date=event_date,
                    relationship_type="person_organisation",
                )
            )

    # Pattern B: Organisational auditors (بازرس اصلی / علی البدل)
    auditor_re = re.compile(
        r"(موسسه\s+حسابرسی[^،.\n]+?)\s*(?:به\s+شناسه\s+ملی|ش\s*م)\s*(\d{11})\s*(?:به\s+عنوان|بعنوان)?\s*(بازرس\s+اصلی|بازرس\s+علی\s*البدل)"
    )
    for m in auditor_re.finditer(norm):
        aud_name = _clean_org_name(m.group(1))
        aud_nid = m.group(2)
        aud_role = m.group(3).strip()
        ents.append(_make_raw(doc, "organisation", aud_name, pos, national_id=aud_nid))
        if primary_name:
            ents.append(
                _make_raw(
                    doc,
                    "relationship",
                    f"{aud_name} -> {aud_role} @ {primary_name}",
                    pos,
                    organisation_name=primary_name,
                    related_organisation=aud_name,
                    role=aud_role,
                    date=event_date,
                    relationship_type="organisation_organisation",
                )
            )

    if "سازمان بورس و اوراق بهادار" in norm:
        ents.append(_make_raw(doc, "organisation", "سازمان بورس و اوراق بهادار", pos))

    return ents


def _extract_docx_entities(records: List[Dict[str, Any]], doc: str, primary_org: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Extract structured role-based orgs and amounts from doc_01.docx-style disclosures."""
    ents: List[Dict[str, Any]] = []
    primary_name = primary_org["name"] if primary_org else None

    role_prefixes = {
        "ناشر": "ناشر",
        "ضامن": "ضامن",
        "حسابرس": "حسابرس",
        "متعهدین پذیره نویسی": "متعهد پذیره‌نویسی",
        "بازارگردانان": "بازارگردان",
        "عامل فروش": "عامل فروش",
        "عامل پرداخت": "عامل پرداخت",
    }

    for r in records:
        raw_txt = r.get("source_text", "")
        pos = r.get("source_location", "")
        norm = normalize_persian(raw_txt)

        ents.extend(_extract_dates(raw_txt, doc, pos))
        ents.extend(_extract_amounts(raw_txt, doc, pos))

        for prefix, role in role_prefixes.items():
            if norm.startswith(prefix + ":"):
                val = norm.split(":", 1)[1].strip()
                # Split syndicates if present
                val = re.sub(r"^سندیکایی\s+متشکل\s+از\s+", "", val)
                parts = re.split(r"\s+و\s+(?=شرکت|صندوق|بانک|موسسه)|[،,;؛]", val)
                for part in parts:
                    org_name = _clean_org_name(part)
                    if len(org_name) > 4 and any(k in org_name for k in ("شرکت", "بانک", "موسسه", "صندوق")):
                        ents.append(_make_raw(doc, "organisation", org_name, pos))
                        if primary_name and normalize_org_key(org_name) != normalize_org_key(primary_name):
                            ents.append(
                                _make_raw(
                                    doc,
                                    "relationship",
                                    f"{org_name} -> {role} @ {primary_name}",
                                    pos,
                                    organisation_name=primary_name,
                                    related_organisation=org_name,
                                    role=role,
                                    relationship_type="organisation_organisation",
                                )
                            )

        # Table row with underlying shares
        if "سهام شرکت" in norm:
            cells = [c.strip() for c in norm.split("|")]
            if cells:
                m_sh = re.search(r"سهام\s+(شرکت\s+[^|]+)", cells[0])
                if m_sh:
                    org_name = _clean_org_name(m_sh.group(1))
                    ents.append(_make_raw(doc, "organisation", org_name, pos))
                    if primary_name:
                        ents.append(
                            _make_raw(
                                doc,
                                "relationship",
                                f"{org_name} -> سهام پایه اوراق @ {primary_name}",
                                pos,
                                organisation_name=primary_name,
                                related_organisation=org_name,
                                role="سهام پایه اوراق اجاره",
                                relationship_type="organisation_organisation",
                            )
                        )
            for c in cells:
                if re.fullmatch(r"[\d,،]+", c) and len(c.replace(",", "").replace("،", "")) >= 4:
                    num = int(c.replace(",", "").replace("،", ""))
                    ents.append(_make_raw(doc, "amount", c, pos, numeric_value=num, unit="میلیون ریال/ریال/سهم"))

    return ents


def _extract_codal_pdf_entities(
    records: List[Dict[str, Any]], doc: str, primary_org: Optional[Dict[str, Any]], event_date: Optional[str]
) -> List[Dict[str, Any]]:
    """Extract entities and relationships from Codal PDF tables and narratives."""
    ents: List[Dict[str, Any]] = []
    primary_name = primary_org["name"] if primary_org else None

    for r in records:
        raw_txt = r.get("source_text", "")
        pos = r.get("source_location", "")
        method = r.get("extraction_method", "")
        norm = normalize_persian(raw_txt)

        if method != "table":
            ents.extend(_extract_dates(raw_txt, doc, pos))
            ents.extend(_extract_amounts(raw_txt, doc, pos))

        # Board composition table rows (doc_09.pdf, doc_14.pdf)
        if method == "table" and "cells" in r:
            cells = [normalize_persian(c) for c in r["cells"]]
            # 13-column board composition table
            if len(cells) >= 8 and _NID_11_RE.fullmatch(cells[2] if len(cells) > 2 else ""):
                new_org = _clean_org_name(cells[1])
                org_nid = cells[2]
                old_rep = _clean_person_name(cells[3])
                new_rep = _clean_person_name(cells[4])
                nc_match = _NC_10_RE.search(cells[5])
                nc = nc_match.group(1) if nc_match else None
                role = cells[6].strip() if len(cells) > 6 else "عضو هیئت مدیره"

                if new_org:
                    ents.append(_make_raw(doc, "organisation", new_org, pos, national_id=org_nid))
                if new_rep and new_rep != "فاقد نماینده":
                    ents.append(_make_raw(doc, "person", new_rep, pos, national_code=nc))
                    if primary_name:
                        ents.append(
                            _make_raw(
                                doc,
                                "relationship",
                                f"{new_rep} -> {role} @ {primary_name}",
                                pos,
                                person_name=new_rep,
                                person_national_code=nc,
                                organisation_name=primary_name,
                                represented_organisation=new_org,
                                role=role,
                                date=event_date,
                                relationship_type="person_organisation",
                            )
                        )
                if primary_name and new_org:
                    ents.append(
                        _make_raw(
                            doc,
                            "relationship",
                            f"{new_org} -> عضو حقوقی هیئت مدیره @ {primary_name}",
                            pos,
                            organisation_name=primary_name,
                            related_organisation=new_org,
                            role="عضو حقوقی هیئت مدیره",
                            date=event_date,
                            relationship_type="organisation_organisation",
                        )
                    )
                continue

            # CEO table row (doc_06.pdf, doc_16.pdf)
            if len(cells) >= 3 and _NC_10_RE.search(" ".join(cells)):
                joined = " ".join(cells)
                m_ceo = re.search(r"([\u0600-\u06ff\s]{3,40}?)\s*(\d{10})", joined)
                if m_ceo and "کد ملی" not in m_ceo.group(1):
                    pname = _clean_person_name(m_ceo.group(1))
                    nc = m_ceo.group(2)
                    ents.append(_make_raw(doc, "person", pname, pos, national_code=nc))
                    if primary_name:
                        ents.append(
                            _make_raw(
                                doc,
                                "relationship",
                                f"{pname} -> مدیرعامل @ {primary_name}",
                                pos,
                                person_name=pname,
                                person_national_code=nc,
                                organisation_name=primary_name,
                                role="مدیرعامل",
                                date=event_date,
                                relationship_type="person_organisation",
                            )
                        )
                continue

            # Shareholder table row (doc_15.pdf)
            joined_cells = " ".join(c for c in cells if c)
            if "%" in joined_cells:
                m_sh = re.search(r"(.+?)\s+(\d+)\s+([\d.]+)\s*%", joined_cells) or re.search(
                    r"%\s*([\d.]+)\s+(\d+)\s+(.+)", joined_cells
                )
                if m_sh:
                    if m_sh.re.pattern.startswith("(.+?)"):
                        sh_org, shares, pct = _clean_org_name(m_sh.group(1)), m_sh.group(2), m_sh.group(3)
                    else:
                        pct, shares, sh_org = m_sh.group(1), m_sh.group(2), _clean_org_name(m_sh.group(3))
                    if "جمع" not in sh_org:
                        ents.append(_make_raw(doc, "organisation", sh_org, pos))
                        ents.append(_make_raw(doc, "amount", f"{shares} سهم ({pct}%)", pos, numeric_value=int(shares), unit="سهم"))
                        if primary_name:
                            ents.append(
                                _make_raw(
                                    doc,
                                    "relationship",
                                    f"{sh_org} -> سهامدار ({pct}%) @ {primary_name}",
                                    pos,
                                    organisation_name=primary_name,
                                    related_organisation=sh_org,
                                    role=f"سهامدار ({pct}%)",
                                    date=event_date,
                                    relationship_type="organisation_organisation",
                                )
                            )
                continue

        # Narrative mentions in doc_04, doc_12, doc_15
        if method != "table":
            for m in re.finditer(r"(شرکت\s+(?:پترو\s+پالایش\s+کنگان|ملی\s+نفت\s*کش\s+ایران))", norm):
                org_n = _clean_org_name(m.group(1))
                ents.append(_make_raw(doc, "organisation", org_n, pos))

            # Registered capital in doc_04 / doc_12
            m_cap = re.search(r"سرمایه\s+ثبت\s+شده\s*:\s*(\d+)", norm)
            if m_cap and int(m_cap.group(1)) > 0:
                ents.append(_make_raw(doc, "amount", m_cap.group(1), pos, numeric_value=int(m_cap.group(1)), unit="میلیون ریال"))

            # Presidium in doc_15.pdf
            if "شماره ملی" in norm and ("رییس مجمع" in norm or "رئیس مجمع" in norm or "ناظر" in norm or "دبیر مجمع" in norm):
                ents.extend(_extract_gazette_entities(raw_txt, doc, pos, primary_org, event_date))

    return ents


def _extract_xls_html_entities(records: List[Dict[str, Any]], doc: str) -> List[Dict[str, Any]]:
    """Extract dates and key financial totals from Codal HTML/XLS financial statements."""
    ents: List[Dict[str, Any]] = []
    key_rows = {
        "جمع دارایی ها",
        "جمع داراییهای جاری",
        "جمع بدهی ها",
        "جمع حقوق صاحبان سهام",
        "سرمایه",
        "سود (زیان) خالص",
        "سود (زیان) عملیاتی",
        "سود سهام مصوب",
        "موجودی نقد در پایان دوره",
    }

    for r in records:
        raw_txt = r.get("source_text", "")
        pos = r.get("source_location", "")
        ents.extend(_extract_dates(raw_txt, doc, pos))
        norm = normalize_persian(raw_txt)
        cells = [c.strip() for c in norm.split("|")]
        if not cells:
            continue
        label = cells[0].replace("های", " ها").strip()
        if any(k in norm for k in key_rows):
            for c in cells[1:]:
                clean_c = c.strip("() ")
                if re.fullmatch(r"[\d,]+", clean_c) and len(clean_c.replace(",", "")) >= 4:
                    val = int(clean_c.replace(",", ""))
                    if c.startswith("(") and c.endswith(")"):
                        val = -val
                    ents.append(_make_raw(doc, "amount", c, pos, numeric_value=val, unit="میلیون ریال", context=cells[0]))
                    break

    return ents


def extract_document(records: List[Dict[str, Any]], doc_name: str) -> Dict[str, Any]:
    """Run structured + pattern extraction on a single loaded document."""
    primary_org = _detect_primary_org(records, doc_name)
    all_dates: List[Dict[str, Any]] = []
    ents: List[Dict[str, Any]] = []

    if primary_org:
        ents.append(
            _make_raw(
                doc_name,
                "organisation",
                primary_org["name"],
                "header",
                national_id=primary_org.get("national_id"),
                registration_number=primary_org.get("registration_number"),
                symbol=primary_org.get("symbol"),
                is_primary=True,
            )
        )

    # First pass to find primary event date
    for r in records:
        all_dates.extend(_extract_dates(r.get("source_text", ""), doc_name, r.get("source_location", "")))
    event_date = all_dates[0]["normalized"] if all_dates else None

    suffix = doc_name.lower().rsplit(".", 1)[-1]
    if suffix == "txt" or (suffix == "pdf" and any(r.get("extraction_method") == "ocr" for r in records)):
        for r in records:
            txt = r.get("source_text", "")
            pos = r.get("source_location", "")
            ents.extend(_extract_dates(txt, doc_name, pos))
            ents.extend(_extract_amounts(txt, doc_name, pos))
            ents.extend(_extract_gazette_entities(txt, doc_name, pos, primary_org, event_date))
    elif suffix == "docx":
        ents.extend(_extract_docx_entities(records, doc_name, primary_org))
    elif suffix in ("xls", "html"):
        ents.extend(_extract_xls_html_entities(records, doc_name))
    elif suffix == "pdf":
        ents.extend(_extract_codal_pdf_entities(records, doc_name, primary_org, event_date))

    return {
        "doc": doc_name,
        "primary_organisation": primary_org,
        "extractions": ents,
    }
