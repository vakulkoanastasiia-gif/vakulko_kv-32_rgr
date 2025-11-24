--
-- PostgreSQL database dump
--

-- Dumped from database version 15.10
-- Dumped by pg_dump version 16.4

-- Started on 2025-10-26 18:48:42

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

--
-- TOC entry 6 (class 2615 OID 16891)
-- Name: simple_shop; Type: SCHEMA; Schema: -; Owner: postgres
--

CREATE SCHEMA simple_shop;


ALTER SCHEMA simple_shop OWNER TO postgres;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 216 (class 1259 OID 16893)
-- Name: customer; Type: TABLE; Schema: simple_shop; Owner: postgres
--

CREATE TABLE simple_shop.customer (
    customer_id bigint NOT NULL,
    full_name text NOT NULL,
    email text NOT NULL
);


ALTER TABLE simple_shop.customer OWNER TO postgres;

--
-- TOC entry 215 (class 1259 OID 16892)
-- Name: customer_customer_id_seq; Type: SEQUENCE; Schema: simple_shop; Owner: postgres
--

CREATE SEQUENCE simple_shop.customer_customer_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE simple_shop.customer_customer_id_seq OWNER TO postgres;

--
-- TOC entry 3359 (class 0 OID 0)
-- Dependencies: 215
-- Name: customer_customer_id_seq; Type: SEQUENCE OWNED BY; Schema: simple_shop; Owner: postgres
--

ALTER SEQUENCE simple_shop.customer_customer_id_seq OWNED BY simple_shop.customer.customer_id;


--
-- TOC entry 220 (class 1259 OID 16914)
-- Name: order; Type: TABLE; Schema: simple_shop; Owner: postgres
--

CREATE TABLE simple_shop."order" (
    order_id bigint NOT NULL,
    customer_id bigint NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE simple_shop."order" OWNER TO postgres;

--
-- TOC entry 222 (class 1259 OID 16927)
-- Name: order_item; Type: TABLE; Schema: simple_shop; Owner: postgres
--

CREATE TABLE simple_shop.order_item (
    order_item_id bigint NOT NULL,
    order_id bigint NOT NULL,
    product_id bigint NOT NULL,
    qty integer NOT NULL,
    price_cents integer NOT NULL,
    CONSTRAINT order_item_price_cents_check CHECK ((price_cents >= 0)),
    CONSTRAINT order_item_qty_check CHECK ((qty > 0))
);


ALTER TABLE simple_shop.order_item OWNER TO postgres;

--
-- TOC entry 221 (class 1259 OID 16926)
-- Name: order_item_order_item_id_seq; Type: SEQUENCE; Schema: simple_shop; Owner: postgres
--

CREATE SEQUENCE simple_shop.order_item_order_item_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE simple_shop.order_item_order_item_id_seq OWNER TO postgres;

--
-- TOC entry 3360 (class 0 OID 0)
-- Dependencies: 221
-- Name: order_item_order_item_id_seq; Type: SEQUENCE OWNED BY; Schema: simple_shop; Owner: postgres
--

ALTER SEQUENCE simple_shop.order_item_order_item_id_seq OWNED BY simple_shop.order_item.order_item_id;


--
-- TOC entry 219 (class 1259 OID 16913)
-- Name: order_order_id_seq; Type: SEQUENCE; Schema: simple_shop; Owner: postgres
--

CREATE SEQUENCE simple_shop.order_order_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE simple_shop.order_order_id_seq OWNER TO postgres;

--
-- TOC entry 3361 (class 0 OID 0)
-- Dependencies: 219
-- Name: order_order_id_seq; Type: SEQUENCE OWNED BY; Schema: simple_shop; Owner: postgres
--

ALTER SEQUENCE simple_shop.order_order_id_seq OWNED BY simple_shop."order".order_id;


--
-- TOC entry 218 (class 1259 OID 16904)
-- Name: product; Type: TABLE; Schema: simple_shop; Owner: postgres
--

CREATE TABLE simple_shop.product (
    product_id bigint NOT NULL,
    name text NOT NULL,
    price_cents integer NOT NULL,
    CONSTRAINT product_price_cents_check CHECK ((price_cents >= 0))
);


ALTER TABLE simple_shop.product OWNER TO postgres;

--
-- TOC entry 217 (class 1259 OID 16903)
-- Name: product_product_id_seq; Type: SEQUENCE; Schema: simple_shop; Owner: postgres
--

CREATE SEQUENCE simple_shop.product_product_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE simple_shop.product_product_id_seq OWNER TO postgres;

--
-- TOC entry 3362 (class 0 OID 0)
-- Dependencies: 217
-- Name: product_product_id_seq; Type: SEQUENCE OWNED BY; Schema: simple_shop; Owner: postgres
--

ALTER SEQUENCE simple_shop.product_product_id_seq OWNED BY simple_shop.product.product_id;


--
-- TOC entry 3189 (class 2604 OID 16896)
-- Name: customer customer_id; Type: DEFAULT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop.customer ALTER COLUMN customer_id SET DEFAULT nextval('simple_shop.customer_customer_id_seq'::regclass);


--
-- TOC entry 3191 (class 2604 OID 16917)
-- Name: order order_id; Type: DEFAULT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop."order" ALTER COLUMN order_id SET DEFAULT nextval('simple_shop.order_order_id_seq'::regclass);


--
-- TOC entry 3193 (class 2604 OID 16930)
-- Name: order_item order_item_id; Type: DEFAULT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop.order_item ALTER COLUMN order_item_id SET DEFAULT nextval('simple_shop.order_item_order_item_id_seq'::regclass);


--
-- TOC entry 3190 (class 2604 OID 16907)
-- Name: product product_id; Type: DEFAULT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop.product ALTER COLUMN product_id SET DEFAULT nextval('simple_shop.product_product_id_seq'::regclass);


--
-- TOC entry 3198 (class 2606 OID 16902)
-- Name: customer customer_email_key; Type: CONSTRAINT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop.customer
    ADD CONSTRAINT customer_email_key UNIQUE (email);


--
-- TOC entry 3200 (class 2606 OID 16900)
-- Name: customer customer_pkey; Type: CONSTRAINT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop.customer
    ADD CONSTRAINT customer_pkey PRIMARY KEY (customer_id);


--
-- TOC entry 3206 (class 2606 OID 16936)
-- Name: order_item order_item_order_id_product_id_key; Type: CONSTRAINT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop.order_item
    ADD CONSTRAINT order_item_order_id_product_id_key UNIQUE (order_id, product_id);


--
-- TOC entry 3208 (class 2606 OID 16934)
-- Name: order_item order_item_pkey; Type: CONSTRAINT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop.order_item
    ADD CONSTRAINT order_item_pkey PRIMARY KEY (order_item_id);


--
-- TOC entry 3204 (class 2606 OID 16920)
-- Name: order order_pkey; Type: CONSTRAINT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop."order"
    ADD CONSTRAINT order_pkey PRIMARY KEY (order_id);


--
-- TOC entry 3202 (class 2606 OID 16912)
-- Name: product product_pkey; Type: CONSTRAINT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop.product
    ADD CONSTRAINT product_pkey PRIMARY KEY (product_id);


--
-- TOC entry 3209 (class 2606 OID 16957)
-- Name: order order_customer_id_fkey; Type: FK CONSTRAINT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop."order"
    ADD CONSTRAINT order_customer_id_fkey FOREIGN KEY (customer_id) REFERENCES simple_shop.customer(customer_id) ON DELETE RESTRICT;


--
-- TOC entry 3210 (class 2606 OID 16962)
-- Name: order_item order_item_order_id_fkey; Type: FK CONSTRAINT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop.order_item
    ADD CONSTRAINT order_item_order_id_fkey FOREIGN KEY (order_id) REFERENCES simple_shop."order"(order_id) ON DELETE RESTRICT;


--
-- TOC entry 3211 (class 2606 OID 16942)
-- Name: order_item order_item_product_id_fkey; Type: FK CONSTRAINT; Schema: simple_shop; Owner: postgres
--

ALTER TABLE ONLY simple_shop.order_item
    ADD CONSTRAINT order_item_product_id_fkey FOREIGN KEY (product_id) REFERENCES simple_shop.product(product_id) ON DELETE RESTRICT;


-- Completed on 2025-10-26 18:48:43

--
-- PostgreSQL database dump complete
--

