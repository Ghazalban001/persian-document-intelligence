
# Problem Understanding

## 1. Dataset Understanding

The corpus contains 20 Persian documents (10 PDF, 8 TXT, 1 DOCX, and 1 XLS by extension), including corporate disclosures, financial statements, board appointments, meeting invitations, and formal resolutions.

Key challenges include inconsistent Persian characters and spacing, abbreviated identifiers, missing IDs, historical changes in company names and legal forms, mixed date formats and financial units, complex tables, scanned PDFs, and an HTML file with an XLS extension. Information is also repeated, distributed across pages, and linked across documents.

## 2. Extraction Scope

Extract organizations, people, identifiers, dates, financial amounts with units, and explicitly stated management, representation, auditing, financial, and shareholding relationships. Resolve duplicate entities while preserving name variants, temporal context, document references, original values, and provenance. Distinguish planned, approved, and registered events.

## 3. Out of Scope

Educational details, complex signing authority conditions, detailed legal clauses, and unsupported inferred relationships. Original evidence will be preserved.

## 4. Clarifying Questions

1. How should uncertain entity matches be handled when identifiers are missing?
2. Should all financial amounts be extracted or only those relevant to corporate events and relationships?
3. Which organization-to-organization relationships should be prioritized beyond person-organization relationships?