--
-- PostgreSQL database dump
--

\restrict XJVyIpaMN4OhCaNoRqddCaZ3essVaI47krGlUoCjGoXiHYNnBVTEKOQXew6sVEM

-- Dumped from database version 16.16
-- Dumped by pg_dump version 16.16

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: alembic_version; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.alembic_version (
    version_num character varying(32) NOT NULL
);


ALTER TABLE public.alembic_version OWNER TO postgres;

--
-- Name: audit_events; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.audit_events (
    event_id character varying(36) NOT NULL,
    "timestamp" timestamp with time zone NOT NULL,
    tenant_id character varying(36),
    actor_user_id character varying(36),
    event_type character varying(100) NOT NULL,
    resource_type character varying(100) NOT NULL,
    resource_id character varying(255),
    action character varying(100) NOT NULL,
    outcome character varying(50) NOT NULL,
    request_id character varying(64),
    trace_id character varying(64),
    source_ip character varying(64),
    user_agent character varying(512),
    metadata_json json NOT NULL
);


ALTER TABLE public.audit_events OWNER TO postgres;

--
-- Name: document_chunks; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.document_chunks (
    id character varying(36) NOT NULL,
    document_id character varying(36) NOT NULL,
    version_id character varying(36) NOT NULL,
    page_number integer NOT NULL,
    page_numbers_json json NOT NULL,
    chunk_index integer NOT NULL,
    chunk_type character varying(50) DEFAULT 'text'::character varying NOT NULL,
    content text NOT NULL,
    source_block_ids_json json NOT NULL,
    section_path character varying(512) DEFAULT ''::character varying NOT NULL,
    table_id character varying(36),
    token_count integer DEFAULT 0 NOT NULL,
    char_count integer DEFAULT 0 NOT NULL,
    metadata_json json NOT NULL,
    created_at timestamp with time zone NOT NULL,
    tenant_id character varying(36) DEFAULT 'default_tenant'::character varying NOT NULL
);


ALTER TABLE public.document_chunks OWNER TO postgres;

--
-- Name: document_pages; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.document_pages (
    id character varying(36) NOT NULL,
    document_id character varying(36) NOT NULL,
    version_id character varying(36) NOT NULL,
    page_number integer NOT NULL,
    text_content text NOT NULL,
    extraction_method character varying(50) DEFAULT 'native'::character varying NOT NULL,
    has_images boolean DEFAULT false NOT NULL,
    confidence double precision DEFAULT '1'::double precision NOT NULL,
    width double precision DEFAULT '0'::double precision NOT NULL,
    height double precision DEFAULT '0'::double precision NOT NULL,
    blocks_json json NOT NULL,
    tables_json json NOT NULL,
    metadata_json json NOT NULL,
    tenant_id character varying(36) DEFAULT 'default_tenant'::character varying NOT NULL
);


ALTER TABLE public.document_pages OWNER TO postgres;

--
-- Name: document_versions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.document_versions (
    id character varying(36) NOT NULL,
    document_id character varying(36) NOT NULL,
    version_number integer NOT NULL,
    storage_uri character varying(512) NOT NULL,
    file_hash_sha256 character varying(64) NOT NULL,
    filename character varying(255) DEFAULT ''::character varying NOT NULL,
    file_size_bytes integer DEFAULT 0 NOT NULL,
    mime_type character varying(100) DEFAULT 'application/pdf'::character varying NOT NULL,
    pages_count integer DEFAULT 0 NOT NULL,
    created_at timestamp with time zone NOT NULL,
    metadata_json json NOT NULL,
    tenant_id character varying(36) DEFAULT 'default_tenant'::character varying NOT NULL
);


ALTER TABLE public.document_versions OWNER TO postgres;

--
-- Name: documents; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.documents (
    id character varying(36) NOT NULL,
    title character varying(255) NOT NULL,
    document_type character varying(50) NOT NULL,
    ticker_symbol character varying(20),
    fiscal_year integer,
    fiscal_period character varying(20),
    storage_uri character varying(512) DEFAULT ''::character varying NOT NULL,
    file_hash_sha256 character varying(64) NOT NULL,
    pages_count integer DEFAULT 0 NOT NULL,
    current_version_id character varying(36),
    metadata_json json NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    tenant_id character varying(36) DEFAULT 'default_tenant'::character varying NOT NULL,
    user_id character varying(36)
);


ALTER TABLE public.documents OWNER TO postgres;

--
-- Name: ingestion_jobs; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.ingestion_jobs (
    id character varying(36) NOT NULL,
    document_id character varying(36) NOT NULL,
    version_id character varying(36) DEFAULT ''::character varying NOT NULL,
    status character varying(50) DEFAULT 'pending'::character varying NOT NULL,
    current_stage character varying(50) DEFAULT 'queued'::character varying NOT NULL,
    progress_pct double precision DEFAULT '0'::double precision NOT NULL,
    chunks_indexed integer DEFAULT 0 NOT NULL,
    error_message text,
    error_stage character varying(50),
    error_details_json json NOT NULL,
    created_at timestamp with time zone NOT NULL,
    started_at timestamp with time zone,
    completed_at timestamp with time zone,
    tenant_id character varying(36) DEFAULT 'default_tenant'::character varying NOT NULL,
    user_id character varying(36)
);


ALTER TABLE public.ingestion_jobs OWNER TO postgres;

--
-- Name: refresh_tokens; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.refresh_tokens (
    token_id character varying(36) NOT NULL,
    user_id character varying(36) NOT NULL,
    tenant_id character varying(36) NOT NULL,
    token_hash character varying(64) NOT NULL,
    expires_at timestamp with time zone NOT NULL,
    revoked boolean DEFAULT false NOT NULL,
    created_at timestamp with time zone NOT NULL,
    rotated_to_token_id character varying(36)
);


ALTER TABLE public.refresh_tokens OWNER TO postgres;

--
-- Name: tenants; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.tenants (
    id character varying(36) NOT NULL,
    name character varying(255) NOT NULL,
    status character varying(50) DEFAULT 'active'::character varying NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    metadata_json json NOT NULL
);


ALTER TABLE public.tenants OWNER TO postgres;

--
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    id character varying(36) NOT NULL,
    tenant_id character varying(36) NOT NULL,
    email character varying(255) NOT NULL,
    hashed_password character varying(255) NOT NULL,
    role character varying(50) DEFAULT 'member'::character varying NOT NULL,
    status character varying(50) DEFAULT 'active'::character varying NOT NULL,
    created_at timestamp with time zone NOT NULL,
    updated_at timestamp with time zone NOT NULL,
    last_login_at timestamp with time zone,
    metadata_json json NOT NULL
);


ALTER TABLE public.users OWNER TO postgres;

--
-- Data for Name: alembic_version; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.alembic_version (version_num) FROM stdin;
0002_phase10_security_schema
\.


--
-- Data for Name: audit_events; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.audit_events (event_id, "timestamp", tenant_id, actor_user_id, event_type, resource_type, resource_id, action, outcome, request_id, trace_id, source_ip, user_agent, metadata_json) FROM stdin;
164ecedc-af76-48af-a9d1-fc2720301158	2026-12-13 05:19:03.284528+00	\N	\N	USER_LOGIN_FAILURE	auth	\N	login	DENIED	cda56593-a80a-460c-b6c2-d766838341b2	25ac22c3-e4b8-496f-bc1b-7f2bf1c7e474	172.23.0.1	python-httpx/0.28.1	{"email": "tenant_a@financial.org", "reason": "user_not_found"}
2b7fcfc9-5502-40c2-bbb8-cb0d32c78dab	2026-12-13 05:19:46.264546+00	fd6df785-1aab-4155-ad56-eacfb9a0290f	c69203e4-8bad-41a4-90a1-cd74e892c477	USER_CREATED	user	c69203e4-8bad-41a4-90a1-cd74e892c477	register	SUCCESS	8a1f9faa-5d25-448f-9b1a-8dcf2eb51a6d	ae476e01-b03e-4c03-a4fa-39a3c21c2081	172.23.0.1	python-httpx/0.28.1	{}
7395e296-8384-40b0-90ea-6c8b13e7f49e	2026-12-13 05:19:46.41079+00	6ea8aae9-e133-4836-8e49-fc5206554c8a	da1149b8-2f6a-4d27-bc42-138440fc1937	USER_CREATED	user	da1149b8-2f6a-4d27-bc42-138440fc1937	register	SUCCESS	a4ee2965-ba6e-47e6-9047-caab8bc89839	245f6e22-2ee6-4f62-b128-262c34b828b5	172.23.0.1	python-httpx/0.28.1	{}
deccc09f-2a90-4c82-8b8c-2b0f49063dca	2026-12-13 05:19:49.807808+00	fd6df785-1aab-4155-ad56-eacfb9a0290f	c69203e4-8bad-41a4-90a1-cd74e892c477	USER_LOGIN_SUCCESS	auth	\N	login	SUCCESS	1c8ad47e-1089-45e3-9db6-9eb84fbc493b	69d6ed8d-1213-4f07-8332-1ce99df5b6d8	172.23.0.1	python-httpx/0.28.1	{}
a3824710-375e-4e2b-9ea9-fde918e4386b	2026-12-13 05:19:53.455661+00	fd6df785-1aab-4155-ad56-eacfb9a0290f	c69203e4-8bad-41a4-90a1-cd74e892c477	DOCUMENT_CREATED	document	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	upload	SUCCESS	ee9176ed-c8f7-457c-b378-97c914d1a9bb	fc1f6454-da43-4f4b-8398-480a95cc9e9c	172.23.0.1	python-httpx/0.28.1	{"filename": "acme_10k_2023.pdf", "version_id": "82c8218e-45a4-4d15-b17f-97f742ad6565"}
02b420e0-4a4a-407e-b6c2-8796c40f676c	2026-12-13 05:20:15.113038+00	6ea8aae9-e133-4836-8e49-fc5206554c8a	da1149b8-2f6a-4d27-bc42-138440fc1937	USER_LOGIN_SUCCESS	auth	\N	login	SUCCESS	ed0c7f35-8709-487c-9601-bb69c8e01691	5d1065d1-1b2d-4bb9-b02f-e7628c748c9c	172.23.0.1	python-httpx/0.28.1	{}
20944936-064d-4fc7-a637-28ff9f4f9790	2026-12-13 05:20:15.16046+00	6ea8aae9-e133-4836-8e49-fc5206554c8a	da1149b8-2f6a-4d27-bc42-138440fc1937	UNAUTHORIZED_ACCESS_ATTEMPT	document	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	read	DENIED	9d1d7475-0d74-422a-b1d5-602cb9171035	95cfa2ee-f816-46c8-a23e-14eff3054751	172.23.0.1	python-httpx/0.28.1	{}
16ab2562-7936-4562-a0b9-0c4c15fd0e0c	2026-12-13 05:20:53.354885+00	fd6df785-1aab-4155-ad56-eacfb9a0290f	c69203e4-8bad-41a4-90a1-cd74e892c477	USER_LOGIN_SUCCESS	auth	\N	login	SUCCESS	513344c4-e6c4-4079-8e1d-909790748a66	80633318-192b-4000-9e61-d4253016d8a3	172.23.0.1	python-httpx/0.28.1	{}
8cb7ea71-39ba-4b06-8aec-8fdf1c80a757	2026-12-13 05:20:53.513452+00	fd6df785-1aab-4155-ad56-eacfb9a0290f	c69203e4-8bad-41a4-90a1-cd74e892c477	DOCUMENT_ACCESSED	document	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	read	SUCCESS	978498a6-9b4d-44c8-8c61-8fbe4dbe3398	67d62708-bc5f-4551-a3e1-15a2fdcb5e98	172.23.0.1	python-httpx/0.28.1	{}
dcc667df-bb4e-4840-b50c-1a17339361d8	2026-12-13 05:22:11.688823+00	fd6df785-1aab-4155-ad56-eacfb9a0290f	c69203e4-8bad-41a4-90a1-cd74e892c477	USER_LOGIN_SUCCESS	auth	\N	login	SUCCESS	req-k6e9rgwiw-1797139330924	58e0b09c-ea72-443c-a998-e741c6653088	172.23.0.8	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/160.0.8195.19 Safari/537.36	{}
\.


--
-- Data for Name: document_chunks; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.document_chunks (id, document_id, version_id, page_number, page_numbers_json, chunk_index, chunk_type, content, source_block_ids_json, section_path, table_id, token_count, char_count, metadata_json, created_at, tenant_id) FROM stdin;
a327c0e1-a3e1-4775-abe2-8001c79b260d	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	82c8218e-45a4-4d15-b17f-97f742ad6565	2	[2]	0	table	### Extracted Table (Page 2)\n\n| Assets | December 31, 2023 | December 31, 2022 |\n| --- | --- | --- |\n| Cash and cash equivalents | $ 28,150 | $ 24,680 |\n| Marketable securities | 31,540 | 26,110 |\n| Unrealized investment loss | -1,234.50 | -850.00 |\n| Total Current Assets | $ 58,455.50 | $ 49,940.00 |	[]	ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION	a2f79461-aee8-4a65-b8bc-a22739a59c37	81	302	{"table_title": "Extracted Table (Page 2)", "units": "", "currency": "USD", "scale": 1.0, "page_number": 2}	2026-12-13 05:20:07.450596+00	fd6df785-1aab-4155-ad56-eacfb9a0290f
d987e8f5-c40b-408b-ae1d-90feb1c11821	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	82c8218e-45a4-4d15-b17f-97f742ad6565	1	[1]	1	text	UNITED STATES SECURITIES AND EXCHANGE COMMISSION\nWashington, D.C. 20549\nFORM 10-K\n\nACME FINANCIAL CORP.\nPART I	["ece7eceb-45b0-409e-9eb5-376df0efeac2", "533509e0-e40f-4e2a-a091-df8dbc64ad69"]	General	\N	20	110	{"section_path": "General", "spanned_pages_count": 1, "source_blocks_count": 2}	2026-12-13 05:20:07.45939+00	fd6df785-1aab-4155-ad56-eacfb9a0290f
c3a06f1e-d0e0-48ac-8f25-e9393e6a25ed	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	82c8218e-45a4-4d15-b17f-97f742ad6565	1	[1]	2	text	ITEM 1. BUSINESS\nAcme Financial Corp. is a global enterprise software and financial services company. Our core mission is delivering	["2835b054-ca9f-408b-a56e-7e32161b9baa"]	ITEM 1. BUSINESS	\N	26	132	{"section_path": "ITEM 1. BUSINESS", "spanned_pages_count": 1, "source_blocks_count": 1}	2026-12-13 05:20:07.459495+00	fd6df785-1aab-4155-ad56-eacfb9a0290f
36b76923-a5d7-44f6-9114-06171ad8f3b6	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	82c8218e-45a4-4d15-b17f-97f742ad6565	1	[1]	3	text	ITEM 1A. RISK FACTORS\nOur business is subject to complex regulatory frameworks, macroeconomic volatility, and technological shifts. Adver	["d6edd6eb-a942-4d99-953d-0fd915c5fac6"]	ITEM 1A. RISK FACTORS	\N	23	137	{"section_path": "ITEM 1A. RISK FACTORS", "spanned_pages_count": 1, "source_blocks_count": 1}	2026-12-13 05:20:07.459551+00	fd6df785-1aab-4155-ad56-eacfb9a0290f
27320d14-fd0c-490a-8bd3-70436daaf781	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	82c8218e-45a4-4d15-b17f-97f742ad6565	2	[2]	4	text	ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION\nTotal revenue grew by 18.5% year-over-year driven by cloud expansion.	["e0eafc49-acc2-4ea8-8d9d-1e670c11edd3"]	ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION	\N	24	137	{"section_path": "ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION", "spanned_pages_count": 1, "source_blocks_count": 1}	2026-12-13 05:20:07.459591+00	fd6df785-1aab-4155-ad56-eacfb9a0290f
1aad53b3-7199-4e23-897a-d9082a3e4735	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	82c8218e-45a4-4d15-b17f-97f742ad6565	2	[2]	5	text	ITEM 8. FINANCIAL STATEMENTS AND SUPPLEMENTARY DATA\nCONSOLIDATED BALANCE SHEETS\n(In millions, except share amounts)\n\nAssets December 31, 2023 December 31, 2022\nCash and cash equivalents $ 28,150 $ 24,680\nMarketable securities 31,540 26,110\nUnrealized investment loss (1,234.50) (850.00)\nTotal Current Assets $ 58,455.50 $ 49,940.00	["4b6c6340-541e-4509-bd78-79cb43fb1f4e", "6e3d8034-39a1-4d8c-8813-6922f796eafd"]	ITEM 8. FINANCIAL STATEMENTS AND SUPPLEMENTARY DATA	\N	59	331	{"section_path": "ITEM 8. FINANCIAL STATEMENTS AND SUPPLEMENTARY DATA", "spanned_pages_count": 1, "source_blocks_count": 2}	2026-12-13 05:20:07.459643+00	fd6df785-1aab-4155-ad56-eacfb9a0290f
75702d21-a30e-4133-bd5e-d84ccaf7d191	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	82c8218e-45a4-4d15-b17f-97f742ad6565	3	[3]	6	text	NOTES TO CONSOLIDATED FINANCIAL STATEMENTS\nNote 1. Summary of Significant Accounting Policies\nThe accompanying consolidated financial statements have been prepared in conformity with US GAAP.\nNote 2. Revenue Recognition\nRevenue is recognized when control of the promised goods or services is transferred to customers.	["3ffad3a5-6906-4731-8727-97c7be6224d6"]	Notes to Consolidated Financial Statements	\N	57	317	{"section_path": "Notes to Consolidated Financial Statements", "spanned_pages_count": 1, "source_blocks_count": 1}	2026-12-13 05:20:07.459681+00	fd6df785-1aab-4155-ad56-eacfb9a0290f
\.


--
-- Data for Name: document_pages; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.document_pages (id, document_id, version_id, page_number, text_content, extraction_method, has_images, confidence, width, height, blocks_json, tables_json, metadata_json, tenant_id) FROM stdin;
4cfe53d0-191b-4071-b4b3-479971bb2c61	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	82c8218e-45a4-4d15-b17f-97f742ad6565	1	UNITED STATES SECURITIES AND EXCHANGE COMMISSION\nWashington, D.C. 20549\nFORM 10-K\nACME FINANCIAL CORP.\nPART I\nITEM 1. BUSINESS\nAcme Financial Corp. is a global enterprise software and financial services company. Our core mission is delivering\nITEM 1A. RISK FACTORS\nOur business is subject to complex regulatory frameworks, macroeconomic volatility, and technological shifts. Adver	native	f	1	612	792	[{"id": "ece7eceb-45b0-409e-9eb5-376df0efeac2", "page_number": 1, "block_type": "text", "content": "UNITED STATES SECURITIES AND EXCHANGE COMMISSION\\nWashington, D.C. 20549\\nFORM 10-K", "reading_order": 1, "bounding_box": {"x0": 50.0, "y0": 38.17499923706055, "x1": 372.1020812988281, "y1": 83.51702880859375, "page_width": 612.0, "page_height": 792.0}, "confidence": 1.0, "section_path": "General", "font_size": 11.0, "is_bold": false, "source_method": "native", "metadata": {}}, {"id": "533509e0-e40f-4e2a-a091-df8dbc64ad69", "page_number": 1, "block_type": "text", "content": "ACME FINANCIAL CORP.\\nPART I", "reading_order": 2, "bounding_box": {"x0": 50.0, "y0": 98.63105773925781, "x1": 180.1850128173828, "y1": 128.85906982421875, "page_width": 612.0, "page_height": 792.0}, "confidence": 1.0, "section_path": "General", "font_size": 11.0, "is_bold": false, "source_method": "native", "metadata": {}}, {"id": "2835b054-ca9f-408b-a56e-7e32161b9baa", "page_number": 1, "block_type": "heading", "content": "ITEM 1. BUSINESS\\nAcme Financial Corp. is a global enterprise software and financial services company. Our core mission is delivering", "reading_order": 3, "bounding_box": {"x0": 50.0, "y0": 143.9730987548828, "x1": 613.6292724609375, "y1": 174.20111083984375, "page_width": 612.0, "page_height": 792.0}, "confidence": 1.0, "section_path": "ITEM 1. BUSINESS", "font_size": 11.0, "is_bold": false, "source_method": "native", "metadata": {}}, {"id": "d6edd6eb-a942-4d99-953d-0fd915c5fac6", "page_number": 1, "block_type": "heading", "content": "ITEM 1A. RISK FACTORS\\nOur business is subject to complex regulatory frameworks, macroeconomic volatility, and technological shifts. Adver", "reading_order": 4, "bounding_box": {"x0": 50.0, "y0": 189.3151397705078, "x1": 613.0241088867188, "y1": 219.54315185546875, "page_width": 612.0, "page_height": 792.0}, "confidence": 1.0, "section_path": "ITEM 1A. RISK FACTORS", "font_size": 11.0, "is_bold": false, "source_method": "native", "metadata": {}}]	[]	{"page_index": 0, "filename": "acme_10k_2023.pdf", "multimodal_regions": [{"region_id": "8058878b-c83c-4038-ae1e-296e099e97b9", "block_type": "paragraph", "modality": "text", "reading_order": 1, "bbox": {"x0": 50.0, "y0": 38.17499923706055, "x1": 372.1020812988281, "y1": 83.51702880859375, "page_width": 612.0, "page_height": 792.0}, "content": "UNITED STATES SECURITIES AND EXCHANGE COMMISSION Washington, D.C. 20549 FORM 10-K"}, {"region_id": "89537693-7ff4-420c-a185-9b63233ed09d", "block_type": "heading", "modality": "text", "reading_order": 2, "bbox": {"x0": 50.0, "y0": 98.63105773925781, "x1": 180.1850128173828, "y1": 128.85906982421875, "page_width": 612.0, "page_height": 792.0}, "content": "ACME FINANCIAL CORP. PART I"}, {"region_id": "a8017225-a5ba-408d-8289-1db680be323c", "block_type": "paragraph", "modality": "text", "reading_order": 3, "bbox": {"x0": 50.0, "y0": 143.9730987548828, "x1": 613.6292724609375, "y1": 174.20111083984375, "page_width": 612.0, "page_height": 792.0}, "content": "ITEM 1. BUSINESS Acme Financial Corp. is a global enterprise software and financial services company. Our core mission is delivering"}, {"region_id": "fd5201b6-ca56-46bb-8b93-b0c3d714223c", "block_type": "paragraph", "modality": "text", "reading_order": 4, "bbox": {"x0": 50.0, "y0": 189.3151397705078, "x1": 613.0241088867188, "y1": 219.54315185546875, "page_width": 612.0, "page_height": 792.0}, "content": "ITEM 1A. RISK FACTORS Our business is subject to complex regulatory frameworks, macroeconomic volatility, and technological shifts. Adver"}], "detected_sections": ["General", "ITEM 1. BUSINESS", "ITEM 1A. RISK FACTORS"], "primary_section": "General"}	fd6df785-1aab-4155-ad56-eacfb9a0290f
6ef1a093-632e-4797-92b7-fbf2aa0ce845	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	82c8218e-45a4-4d15-b17f-97f742ad6565	2	ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION\nTotal revenue grew by 18.5% year-over-year driven by cloud expansion.\nITEM 8. FINANCIAL STATEMENTS AND SUPPLEMENTARY DATA\nCONSOLIDATED BALANCE SHEETS\n(In millions, except share amounts)\nAssets December 31, 2023 December 31, 2022\nCash and cash equivalents $ 28,150 $ 24,680\nMarketable securities 31,540 26,110\nUnrealized investment loss (1,234.50) (850.00)\nTotal Current Assets $ 58,455.50 $ 49,940.00	native	f	1	612	792	[{"id": "e0eafc49-acc2-4ea8-8d9d-1e670c11edd3", "page_number": 2, "block_type": "heading", "content": "ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION\\nTotal revenue grew by 18.5% year-over-year driven by cloud expansion.", "reading_order": 1, "bounding_box": {"x0": 50.0, "y0": 38.17499923706055, "x1": 478.1200866699219, "y1": 68.40301513671875, "page_width": 612.0, "page_height": 792.0}, "confidence": 1.0, "section_path": "ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION", "font_size": 11.0, "is_bold": false, "source_method": "native", "metadata": {}}, {"id": "4b6c6340-541e-4509-bd78-79cb43fb1f4e", "page_number": 2, "block_type": "heading", "content": "ITEM 8. FINANCIAL STATEMENTS AND SUPPLEMENTARY DATA\\nCONSOLIDATED BALANCE SHEETS\\n(In millions, except share amounts)", "reading_order": 2, "bounding_box": {"x0": 50.0, "y0": 83.51704406738281, "x1": 384.95001220703125, "y1": 128.85906982421875, "page_width": 612.0, "page_height": 792.0}, "confidence": 1.0, "section_path": "ITEM 8. FINANCIAL STATEMENTS AND SUPPLEMENTARY DATA", "font_size": 11.0, "is_bold": false, "source_method": "native", "metadata": {}}, {"id": "6e3d8034-39a1-4d8c-8813-6922f796eafd", "page_number": 2, "block_type": "text", "content": "Assets December 31, 2023 December 31, 2022\\nCash and cash equivalents $ 28,150 $ 24,680\\nMarketable securities 31,540 26,110\\nUnrealized investment loss (1,234.50) (850.00)\\nTotal Current Assets $ 58,455.50 $ 49,940.00", "reading_order": 3, "bounding_box": {"x0": 50.0, "y0": 169.25, "x1": 350.1698913574219, "y1": 237.94996643066406, "page_width": 612.0, "page_height": 792.0}, "confidence": 1.0, "section_path": "ITEM 8. FINANCIAL STATEMENTS AND SUPPLEMENTARY DATA", "font_size": 10.0, "is_bold": false, "source_method": "native", "metadata": {}}]	[{"id": "a2f79461-aee8-4a65-b8bc-a22739a59c37", "page_number": 2, "title": "Extracted Table (Page 2)", "headers": ["Assets", "December 31, 2023", "December 31, 2022"], "rows": [["Cash and cash equivalents", "$ 28,150", "$ 24,680"], ["Marketable securities", "31,540", "26,110"], ["Unrealized investment loss", "-1,234.50", "-850.00"], ["Total Current Assets", "$ 58,455.50", "$ 49,940.00"]], "units": "", "currency": "USD", "scale": 1.0, "footnotes": [], "bounding_box": {"x0": 50.0, "y0": 169.25, "x1": 350.1698913574219, "y1": 237.94996643066406, "page_width": 612.0, "page_height": 792.0}, "markdown_repr": "### Extracted Table (Page 2)\\n\\n| Assets | December 31, 2023 | December 31, 2022 |\\n| --- | --- | --- |\\n| Cash and cash equivalents | $ 28,150 | $ 24,680 |\\n| Marketable securities | 31,540 | 26,110 |\\n| Unrealized investment loss | -1,234.50 | -850.00 |\\n| Total Current Assets | $ 58,455.50 | $ 49,940.00 |", "metadata": {}}]	{"page_index": 1, "filename": "acme_10k_2023.pdf", "multimodal_regions": [{"region_id": "df69ba8e-974c-41ef-8e15-7975b5187a86", "block_type": "paragraph", "modality": "text", "reading_order": 1, "bbox": {"x0": 50.0, "y0": 38.17499923706055, "x1": 478.1200866699219, "y1": 68.40301513671875, "page_width": 612.0, "page_height": 792.0}, "content": "ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION Total revenue grew by 18.5% year-over-year driven by cloud expansion."}, {"region_id": "a4699855-fd71-40b7-8a77-29814492bdfe", "block_type": "paragraph", "modality": "text", "reading_order": 2, "bbox": {"x0": 50.0, "y0": 83.51704406738281, "x1": 384.95001220703125, "y1": 128.85906982421875, "page_width": 612.0, "page_height": 792.0}, "content": "ITEM 8. FINANCIAL STATEMENTS AND SUPPLEMENTARY DATA CONSOLIDATED BALANCE SHEETS (In millions, except share amounts)"}, {"region_id": "8e7f7553-dd96-4a37-b336-39828aec73e9", "block_type": "paragraph", "modality": "text", "reading_order": 3, "bbox": {"x0": 50.0, "y0": 169.25, "x1": 350.1698913574219, "y1": 237.94996643066406, "page_width": 612.0, "page_height": 792.0}, "content": "Assets                              December 31, 2023    December 31, 2022 Cash and cash equivalents           $ 28,150             $ 24,680 Marketable securities               31,540               26,110 Unrealized investment loss          (1,234.50)           (850.00) Total Current Assets                $ 58,455.50          $ 49,940.00"}], "detected_sections": ["ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION", "ITEM 8. FINANCIAL STATEMENTS AND SUPPLEMENTARY DATA"], "primary_section": "ITEM 7. MANAGEMENT'S DISCUSSION AND ANALYSIS OF FINANCIAL CONDITION"}	fd6df785-1aab-4155-ad56-eacfb9a0290f
87cb363a-16d8-46f9-acab-238df482aaf3	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	82c8218e-45a4-4d15-b17f-97f742ad6565	3	NOTES TO CONSOLIDATED FINANCIAL STATEMENTS\nNote 1. Summary of Significant Accounting Policies\nThe accompanying consolidated financial statements have been prepared in conformity with US GAAP.\nNote 2. Revenue Recognition\nRevenue is recognized when control of the promised goods or services is transferred to customers.	native	f	1	612	792	[{"id": "3ffad3a5-6906-4731-8727-97c7be6224d6", "page_number": 3, "block_type": "heading", "content": "NOTES TO CONSOLIDATED FINANCIAL STATEMENTS\\nNote 1. Summary of Significant Accounting Policies\\nThe accompanying consolidated financial statements have been prepared in conformity with US GAAP.\\nNote 2. Revenue Recognition\\nRevenue is recognized when control of the promised goods or services is transferred to customers.", "reading_order": 1, "bounding_box": {"x0": 50.0, "y0": 38.17499923706055, "x1": 552.556884765625, "y1": 113.74505615234375, "page_width": 612.0, "page_height": 792.0}, "confidence": 1.0, "section_path": "Notes to Consolidated Financial Statements", "font_size": 11.0, "is_bold": false, "source_method": "native", "metadata": {}}]	[]	{"page_index": 2, "filename": "acme_10k_2023.pdf", "multimodal_regions": [{"region_id": "021efa0d-b8b0-47c8-b406-44ce99f7b498", "block_type": "paragraph", "modality": "text", "reading_order": 1, "bbox": {"x0": 50.0, "y0": 38.17499923706055, "x1": 552.556884765625, "y1": 113.74505615234375, "page_width": 612.0, "page_height": 792.0}, "content": "NOTES TO CONSOLIDATED FINANCIAL STATEMENTS Note 1. Summary of Significant Accounting Policies The accompanying consolidated financial statements have been prepared in conformity with US GAAP. Note 2. Revenue Recognition Revenue is recognized when control of the promised goods or services is transferred to customers."}], "detected_sections": ["Notes to Consolidated Financial Statements"], "primary_section": "Notes to Consolidated Financial Statements"}	fd6df785-1aab-4155-ad56-eacfb9a0290f
\.


--
-- Data for Name: document_versions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.document_versions (id, document_id, version_number, storage_uri, file_hash_sha256, filename, file_size_bytes, mime_type, pages_count, created_at, metadata_json, tenant_id) FROM stdin;
82c8218e-45a4-4d15-b17f-97f742ad6565	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	1	s3://financial-documents/tenants/fd6df785-1aab-4155-ad56-eacfb9a0290f/documents/d91a2cc0-b21d-4e10-a13f-3cb234db88f4/versions/82c8218e-45a4-4d15-b17f-97f742ad6565/acme_10k_2023.pdf	54a89c5ed7ea53b678e676224f645670c3aa994b4042187337af084c1a2a0020	acme_10k_2023.pdf	2915	application/pdf	3	2026-12-13 05:19:53.365942+00	{"storage_key": "tenants/fd6df785-1aab-4155-ad56-eacfb9a0290f/documents/d91a2cc0-b21d-4e10-a13f-3cb234db88f4/versions/82c8218e-45a4-4d15-b17f-97f742ad6565/acme_10k_2023.pdf"}	fd6df785-1aab-4155-ad56-eacfb9a0290f
\.


--
-- Data for Name: documents; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.documents (id, title, document_type, ticker_symbol, fiscal_year, fiscal_period, storage_uri, file_hash_sha256, pages_count, current_version_id, metadata_json, created_at, updated_at, tenant_id, user_id) FROM stdin;
d91a2cc0-b21d-4e10-a13f-3cb234db88f4	Acme 10K 2023	other	\N	\N	\N	s3://financial-documents/tenants/fd6df785-1aab-4155-ad56-eacfb9a0290f/documents/d91a2cc0-b21d-4e10-a13f-3cb234db88f4/versions/82c8218e-45a4-4d15-b17f-97f742ad6565/acme_10k_2023.pdf	54a89c5ed7ea53b678e676224f645670c3aa994b4042187337af084c1a2a0020	3	82c8218e-45a4-4d15-b17f-97f742ad6565	{"original_filename": "acme_10k_2023.pdf"}	2026-12-13 05:19:53.32576+00	2026-12-13 05:20:09.532291+00	fd6df785-1aab-4155-ad56-eacfb9a0290f	c69203e4-8bad-41a4-90a1-cd74e892c477
\.


--
-- Data for Name: ingestion_jobs; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.ingestion_jobs (id, document_id, version_id, status, current_stage, progress_pct, chunks_indexed, error_message, error_stage, error_details_json, created_at, started_at, completed_at, tenant_id, user_id) FROM stdin;
299a6af1-bbbc-4017-8278-fc8dfe2a08f4	d91a2cc0-b21d-4e10-a13f-3cb234db88f4	82c8218e-45a4-4d15-b17f-97f742ad6565	completed	completed	100	7	\N	\N	{}	2026-12-13 05:19:53.414691+00	2026-12-13 05:19:53.505278+00	2026-12-13 05:20:09.566387+00	fd6df785-1aab-4155-ad56-eacfb9a0290f	c69203e4-8bad-41a4-90a1-cd74e892c477
\.


--
-- Data for Name: refresh_tokens; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.refresh_tokens (token_id, user_id, tenant_id, token_hash, expires_at, revoked, created_at, rotated_to_token_id) FROM stdin;
c18f5053-a1bf-4d2c-8fbe-f146b355df45	c69203e4-8bad-41a4-90a1-cd74e892c477	fd6df785-1aab-4155-ad56-eacfb9a0290f	0c5f2ce22b933127339fec08d0ffaddb68cc77b07dd96c1cc6537c4e3fb2c282	2026-12-20 05:19:46.236359+00	f	2026-12-13 05:19:46.236493+00	\N
b490cc7f-479c-460c-ab6b-2020c022fec7	da1149b8-2f6a-4d27-bc42-138440fc1937	6ea8aae9-e133-4836-8e49-fc5206554c8a	d78a29b041148bbc2e3ea7d72de8967dea65422fbf6bc725ac131898c2a9e9a2	2026-12-20 05:19:46.402864+00	f	2026-12-13 05:19:46.402882+00	\N
d809ea92-1e10-4059-bc3e-6c4414dd6080	c69203e4-8bad-41a4-90a1-cd74e892c477	fd6df785-1aab-4155-ad56-eacfb9a0290f	fa23a3b467c787507c2fc1865987c1263bf40a23a30179d86aef69cc0eaa7e76	2026-12-20 05:19:49.797443+00	f	2026-12-13 05:19:49.797473+00	\N
82125bca-8d83-431d-a53c-b1aedc2b303e	da1149b8-2f6a-4d27-bc42-138440fc1937	6ea8aae9-e133-4836-8e49-fc5206554c8a	e19a1118ef9a297510ef54aef5244b97dfb8dab729d6190dec8aac1965690109	2026-12-20 05:20:15.100475+00	f	2026-12-13 05:20:15.100551+00	\N
24c929e2-0b9a-40c9-aec8-f947ad70729f	c69203e4-8bad-41a4-90a1-cd74e892c477	fd6df785-1aab-4155-ad56-eacfb9a0290f	353277a992b92fb4087c1f7adaac6da3db28495ac448f3e4305c5d820fb5f016	2026-12-20 05:20:53.330067+00	f	2026-12-13 05:20:53.330145+00	\N
5e2e4e68-1092-450a-84d2-c3f679789af2	c69203e4-8bad-41a4-90a1-cd74e892c477	fd6df785-1aab-4155-ad56-eacfb9a0290f	88d1ffa972e0d7027d77a6b896c2e55e9fbdf8b07c8c24dc8b9e869dae7e7cfe	2026-12-20 05:22:11.642905+00	f	2026-12-13 05:22:11.645492+00	\N
\.


--
-- Data for Name: tenants; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.tenants (id, name, status, created_at, updated_at, metadata_json) FROM stdin;
fd6df785-1aab-4155-ad56-eacfb9a0290f	Tenant-tenant_a	active	2026-12-13 05:19:46.008805+00	2026-12-13 05:19:46.008814+00	{}
6ea8aae9-e133-4836-8e49-fc5206554c8a	Tenant-tenant_b	active	2026-12-13 05:19:46.297549+00	2026-12-13 05:19:46.297557+00	{}
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (id, tenant_id, email, hashed_password, role, status, created_at, updated_at, last_login_at, metadata_json) FROM stdin;
da1149b8-2f6a-4d27-bc42-138440fc1937	6ea8aae9-e133-4836-8e49-fc5206554c8a	tenant_b@financial.org	scrypt$n=16384,r=8,p=1$4530b7773ff743d6d43223050d72344333b6c52bfe8aa7630a0380edf5b920f8$2564cd3dbbd81a4ade1b663ad2f7228427f28686d3eba82a90fc8446c5c63754e52cbc8134176712c3d19373c420afa3eec7ca14b3ba3cb89cfd5444a8e00687	owner	active	2026-12-13 05:19:46.393573+00	2026-12-13 05:20:15.094294+00	2026-12-13 05:20:15.08847+00	{}
c69203e4-8bad-41a4-90a1-cd74e892c477	fd6df785-1aab-4155-ad56-eacfb9a0290f	tenant_a@financial.org	scrypt$n=16384,r=8,p=1$b6b9cee22f4aefb2e7d65bbb6de21464a24b862faeb5fb959a036d7158462de3$24a8120d1875d69bc1bc610937ba74fa38f8464df762bde72b3593d04a2ce1b1733ff5b3a5636ce546fbba8258f0caa2852e25a18752bf4951b69f4779845628	owner	active	2026-12-13 05:19:46.203694+00	2026-12-13 05:22:11.602366+00	2026-12-13 05:22:11.555066+00	{}
\.


--
-- Name: alembic_version alembic_version_pkc; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.alembic_version
    ADD CONSTRAINT alembic_version_pkc PRIMARY KEY (version_num);


--
-- Name: audit_events audit_events_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.audit_events
    ADD CONSTRAINT audit_events_pkey PRIMARY KEY (event_id);


--
-- Name: document_chunks document_chunks_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_chunks
    ADD CONSTRAINT document_chunks_pkey PRIMARY KEY (id);


--
-- Name: document_pages document_pages_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_pages
    ADD CONSTRAINT document_pages_pkey PRIMARY KEY (id);


--
-- Name: document_versions document_versions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_versions
    ADD CONSTRAINT document_versions_pkey PRIMARY KEY (id);


--
-- Name: documents documents_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.documents
    ADD CONSTRAINT documents_pkey PRIMARY KEY (id);


--
-- Name: ingestion_jobs ingestion_jobs_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.ingestion_jobs
    ADD CONSTRAINT ingestion_jobs_pkey PRIMARY KEY (id);


--
-- Name: refresh_tokens refresh_tokens_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.refresh_tokens
    ADD CONSTRAINT refresh_tokens_pkey PRIMARY KEY (token_id);


--
-- Name: tenants tenants_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tenants
    ADD CONSTRAINT tenants_pkey PRIMARY KEY (id);


--
-- Name: document_versions uq_document_version_number; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_versions
    ADD CONSTRAINT uq_document_version_number UNIQUE (document_id, version_number);


--
-- Name: document_pages uq_version_page_number; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_pages
    ADD CONSTRAINT uq_version_page_number UNIQUE (version_id, page_number);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: ix_audit_events_actor_user_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_audit_events_actor_user_id ON public.audit_events USING btree (actor_user_id);


--
-- Name: ix_audit_events_event_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_audit_events_event_type ON public.audit_events USING btree (event_type);


--
-- Name: ix_audit_events_tenant_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_audit_events_tenant_id ON public.audit_events USING btree (tenant_id);


--
-- Name: ix_audit_events_timestamp; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_audit_events_timestamp ON public.audit_events USING btree ("timestamp");


--
-- Name: ix_audit_tenant_time; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_audit_tenant_time ON public.audit_events USING btree (tenant_id, "timestamp");


--
-- Name: ix_chunks_doc_index; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_chunks_doc_index ON public.document_chunks USING btree (document_id, chunk_index);


--
-- Name: ix_chunks_version; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_chunks_version ON public.document_chunks USING btree (version_id);


--
-- Name: ix_doc_tenant_ticker; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_doc_tenant_ticker ON public.documents USING btree (tenant_id, ticker_symbol);


--
-- Name: ix_document_chunks_document_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_document_chunks_document_id ON public.document_chunks USING btree (document_id);


--
-- Name: ix_document_chunks_page_number; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_document_chunks_page_number ON public.document_chunks USING btree (page_number);


--
-- Name: ix_document_chunks_tenant_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_document_chunks_tenant_id ON public.document_chunks USING btree (tenant_id);


--
-- Name: ix_document_chunks_version_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_document_chunks_version_id ON public.document_chunks USING btree (version_id);


--
-- Name: ix_document_pages_document_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_document_pages_document_id ON public.document_pages USING btree (document_id);


--
-- Name: ix_document_pages_tenant_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_document_pages_tenant_id ON public.document_pages USING btree (tenant_id);


--
-- Name: ix_document_pages_version_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_document_pages_version_id ON public.document_pages USING btree (version_id);


--
-- Name: ix_document_versions_document_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_document_versions_document_id ON public.document_versions USING btree (document_id);


--
-- Name: ix_document_versions_file_hash_sha256; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_document_versions_file_hash_sha256 ON public.document_versions USING btree (file_hash_sha256);


--
-- Name: ix_document_versions_tenant_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_document_versions_tenant_id ON public.document_versions USING btree (tenant_id);


--
-- Name: ix_documents_file_hash_sha256; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_documents_file_hash_sha256 ON public.documents USING btree (file_hash_sha256);


--
-- Name: ix_documents_fiscal_year; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_documents_fiscal_year ON public.documents USING btree (fiscal_year);


--
-- Name: ix_documents_tenant_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_documents_tenant_id ON public.documents USING btree (tenant_id);


--
-- Name: ix_documents_ticker_symbol; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_documents_ticker_symbol ON public.documents USING btree (ticker_symbol);


--
-- Name: ix_ingestion_jobs_created_at; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_ingestion_jobs_created_at ON public.ingestion_jobs USING btree (created_at);


--
-- Name: ix_ingestion_jobs_document_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_ingestion_jobs_document_id ON public.ingestion_jobs USING btree (document_id);


--
-- Name: ix_ingestion_jobs_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_ingestion_jobs_status ON public.ingestion_jobs USING btree (status);


--
-- Name: ix_ingestion_jobs_tenant_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_ingestion_jobs_tenant_id ON public.ingestion_jobs USING btree (tenant_id);


--
-- Name: ix_pages_doc_page; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_pages_doc_page ON public.document_pages USING btree (document_id, page_number);


--
-- Name: ix_refresh_tokens_revoked; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_refresh_tokens_revoked ON public.refresh_tokens USING btree (revoked);


--
-- Name: ix_refresh_tokens_tenant_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_refresh_tokens_tenant_id ON public.refresh_tokens USING btree (tenant_id);


--
-- Name: ix_refresh_tokens_token_hash; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_refresh_tokens_token_hash ON public.refresh_tokens USING btree (token_hash);


--
-- Name: ix_refresh_tokens_user_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_refresh_tokens_user_id ON public.refresh_tokens USING btree (user_id);


--
-- Name: ix_tenants_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_tenants_status ON public.tenants USING btree (status);


--
-- Name: ix_users_email; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_users_email ON public.users USING btree (email);


--
-- Name: ix_users_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_users_status ON public.users USING btree (status);


--
-- Name: ix_users_tenant_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_users_tenant_id ON public.users USING btree (tenant_id);


--
-- Name: document_chunks document_chunks_document_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_chunks
    ADD CONSTRAINT document_chunks_document_id_fkey FOREIGN KEY (document_id) REFERENCES public.documents(id) ON DELETE CASCADE;


--
-- Name: document_chunks document_chunks_version_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_chunks
    ADD CONSTRAINT document_chunks_version_id_fkey FOREIGN KEY (version_id) REFERENCES public.document_versions(id) ON DELETE CASCADE;


--
-- Name: document_pages document_pages_document_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_pages
    ADD CONSTRAINT document_pages_document_id_fkey FOREIGN KEY (document_id) REFERENCES public.documents(id) ON DELETE CASCADE;


--
-- Name: document_pages document_pages_version_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_pages
    ADD CONSTRAINT document_pages_version_id_fkey FOREIGN KEY (version_id) REFERENCES public.document_versions(id) ON DELETE CASCADE;


--
-- Name: document_versions document_versions_document_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.document_versions
    ADD CONSTRAINT document_versions_document_id_fkey FOREIGN KEY (document_id) REFERENCES public.documents(id) ON DELETE CASCADE;


--
-- Name: ingestion_jobs ingestion_jobs_document_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.ingestion_jobs
    ADD CONSTRAINT ingestion_jobs_document_id_fkey FOREIGN KEY (document_id) REFERENCES public.documents(id) ON DELETE CASCADE;


--
-- Name: refresh_tokens refresh_tokens_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.refresh_tokens
    ADD CONSTRAINT refresh_tokens_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: users users_tenant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_tenant_id_fkey FOREIGN KEY (tenant_id) REFERENCES public.tenants(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict XJVyIpaMN4OhCaNoRqddCaZ3essVaI47krGlUoCjGoXiHYNnBVTEKOQXew6sVEM

