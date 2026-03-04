# Address Book API

**Responsibility:** address_book — generated and managed per Python Developer assignment.

Minimal FastAPI application for an address book: create, update, delete, and list addresses with coordinates, stored in SQLite. Addresses are validated via Pydantic. You can also retrieve addresses within a given distance from a location (Haversine).

## Features

- **CRUD:** Create, read, update, delete addresses
- **Coordinates:** Each address has `latitude` and `longitude`
- **Storage:** SQLite database (`address_book.db` in project root)
- **Validation:** Pydantic schemas (coordinates, field lengths, etc.)
- **Distance query:** `GET /addresses?latitude=...&longitude=...&distance_km=...` returns addresses within that radius (km)
- **Docs:** Built-in Swagger UI at `/docs`

## Requirements

- Python 3.10+
- Dependencies in `requirements.txt`

## How to run

### 1. Create a virtual environment (recommended)

```bash
cd /Users/jayachandragaddam/Documents/assignement
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the application

```bash
uvicorn address_book.main:app --reload --host 0.0.0.0 --port 8000
```

- API: http://127.0.0.1:8000  
- Swagger UI: http://127.0.0.1:8000/docs  
- ReDoc: http://127.0.0.1:8000/redoc  

The SQLite file `address_book.db` is created automatically on first request (or at startup).

**Logs:** All API and app logs are written to `logs/address_book.log` (and to stdout). The `logs/` folder is created on first run.

## API summary

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST   | `/addresses` | Create address (body: label, street, city, state, postal_code, country, latitude, longitude) |
| GET    | `/addresses` | List all addresses, or with `?latitude=&longitude=&distance_km=` list within radius (km) |
| GET    | `/addresses/{id}` | Get one address by id |
| PUT    | `/addresses/{id}` | Update address (partial body) |
| DELETE | `/addresses/{id}` | Delete address |

## How to work with the API (approach + example payloads)

**Base URL:** `http://127.0.0.1:8000` (when running locally)

Use **Swagger UI** at `http://127.0.0.1:8000/docs` to try these from the browser, or use the curl examples below.

---

### POST – Create an address

**Endpoint:** `POST /addresses`  
**Body:** JSON with required `label`, `latitude`, `longitude`; optional text fields.

**Example payload (JSON):**

```json
{
  "label": "Home",
  "street": "1 Main St",
  "city": "Berlin",
  "state": "Berlin",
  "postal_code": "10115",
  "country": "Germany",
  "latitude": 52.52,
  "longitude": 13.405
}
```

**Minimal payload (only required fields):**

```json
{
  "label": "Office",
  "latitude": 48.8566,
  "longitude": 2.3522
}
```

**curl:**

```bash
curl -X POST "http://127.0.0.1:8000/addresses" \
  -H "Content-Type: application/json" \
  -d '{"label":"Home","street":"1 Main St","city":"Berlin","country":"Germany","latitude":52.52,"longitude":13.405}'
```

**Response:** The created address with `id` (e.g. `{"id":1,"label":"Home",...}`).

---

### GET – List all addresses

**Endpoint:** `GET /addresses`  
**Body:** None.

**curl:**

```bash
curl "http://127.0.0.1:8000/addresses"
```

**Response:** Array of addresses, e.g. `[{"id":1,"label":"Home",...}, ...]`.

---

### GET – Get one address by ID

**Endpoint:** `GET /addresses/{id}`  
Replace `{id}` with the address id (e.g. `1`).

**curl:**

```bash
curl "http://127.0.0.1:8000/addresses/1"
```

**Response:** Single address object or 404 if not found.

---

### GET – Addresses within a distance (km)

**Endpoint:** `GET /addresses?latitude=...&longitude=...&distance_km=...`  
You must provide all three query parameters.

**Example:** All addresses within 10 km of Berlin (52.52, 13.405).

**curl:**

```bash
curl "http://127.0.0.1:8000/addresses?latitude=52.52&longitude=13.405&distance_km=10"
```

**Response:** Array of addresses within that radius.

---

### PUT – Update an address

**Endpoint:** `PUT /addresses/{id}`  
**Body:** JSON with only the fields you want to change (all optional).

**Example payload (partial update):**

```json
{
  "label": "Home Updated",
  "city": "Munich",
  "latitude": 48.1351,
  "longitude": 11.5820
}
```

**curl:**

```bash
curl -X PUT "http://127.0.0.1:8000/addresses/1" \
  -H "Content-Type: application/json" \
  -d '{"label":"Home Updated","city":"Munich","latitude":48.1351,"longitude":11.5820}'
```

**Response:** The updated address object.

---

### DELETE – Delete an address

**Endpoint:** `DELETE /addresses/{id}`  
**Body:** None.

**curl:**

```bash
curl -X DELETE "http://127.0.0.1:8000/addresses/1"
```

**Response:** 204 No Content on success (no body); 404 if address not found.

---

## POST multiple addresses (examples)

Call `POST /addresses` once per address. Example payloads you can use in sequence:

**Address 1 – Home (Berlin):**
```json
{"label":"Home","street":"1 Main St","city":"Berlin","country":"Germany","latitude":52.52,"longitude":13.405}
```

**Address 2 – Office (Munich):**
```json
{"label":"Office","street":"10 Leopoldstr","city":"Munich","country":"Germany","latitude":48.1351,"longitude":11.5820}
```

**Address 3 – Paris:**
```json
{"label":"Paris Branch","street":"5 Rue de Rivoli","city":"Paris","country":"France","latitude":48.8566,"longitude":2.3522}
```

**Address 4 – London:**
```json
{"label":"London HQ","street":"1 Strand","city":"London","country":"UK","latitude":51.5074,"longitude":-0.1278}
```

**curl – post all four in sequence:**
```bash
curl -X POST "http://127.0.0.1:8000/addresses" -H "Content-Type: application/json" -d '{"label":"Home","street":"1 Main St","city":"Berlin","country":"Germany","latitude":52.52,"longitude":13.405}'
curl -X POST "http://127.0.0.1:8000/addresses" -H "Content-Type: application/json" -d '{"label":"Office","street":"10 Leopoldstr","city":"Munich","country":"Germany","latitude":48.1351,"longitude":11.5820}'
curl -X POST "http://127.0.0.1:8000/addresses" -H "Content-Type: application/json" -d '{"label":"Paris Branch","street":"5 Rue de Rivoli","city":"Paris","country":"France","latitude":48.8566,"longitude":2.3522}'
curl -X POST "http://127.0.0.1:8000/addresses" -H "Content-Type: application/json" -d '{"label":"London HQ","street":"1 Strand","city":"London","country":"UK","latitude":51.5074,"longitude":-0.1278}'
```

---

## GET API – explanation and examples

The GET API has **three ways** to retrieve addresses:

### 1. List all addresses

**Request:** `GET /addresses` (no query parameters)

**Meaning:** Return every address in the database.

**Example:**
```bash
curl "http://127.0.0.1:8000/addresses"
```

**Example response:** Array of address objects, e.g.:
```json
[
  {"id":1,"label":"Home","street":"1 Main St","city":"Berlin",...,"latitude":52.52,"longitude":13.405},
  {"id":2,"label":"Office","street":"10 Leopoldstr","city":"Munich",...,"latitude":48.1351,"longitude":11.5820}
]
```

---

### 2. Get one address by ID

**Request:** `GET /addresses/{id}` (e.g. `GET /addresses/1`)

**Meaning:** Return the single address whose `id` matches. Use the `id` returned when you created the address.

**Example:**
```bash
curl "http://127.0.0.1:8000/addresses/1"
```

**Example response:** One address or 404 if not found:
```json
{"id":1,"label":"Home","street":"1 Main St","city":"Berlin","state":null,"postal_code":null,"country":"Germany","latitude":52.52,"longitude":13.405}
```

---

### 3. Get addresses within a distance (km)

**Request:** `GET /addresses?latitude=...&longitude=...&distance_km=...`

**Meaning:** Return only addresses whose coordinates lie **within** the given distance (in kilometres) from the point `(latitude, longitude)`. Distance is computed with the Haversine formula. You **must** pass all three query parameters together; if one is missing or only some are set, the API returns 400.

**Example – all addresses within 880 km of Berlin (52.52, 13.405):**
```bash
curl "http://127.0.0.1:8000/addresses?latitude=52.52&longitude=13.405&distance_km=880"
```

**Example – within 5 km of Paris:**
```bash
curl "http://127.0.0.1:8000/addresses?latitude=48.8566&longitude=2.3522&distance_km=5"
```

**Example response:** Array of addresses within the radius (same shape as “list all”), e.g.:
```json
[
  {"id":1,"label":"Home","street":"1 Main St","city":"Berlin",...,"latitude":52.52,"longitude":13.405}
]
```

---

## Quick reference – example payloads (copy-paste)

| Action        | Method | URL / body |
|---------------|--------|------------|
| Create        | POST   | `/addresses` → `{"label":"Home","latitude":52.52,"longitude":13.405}` |
| List all      | GET    | `/addresses` |
| Get one       | GET    | `/addresses/1` |
| Within 10 km  | GET    | `/addresses?latitude=52.52&longitude=13.405&distance_km=10` |
| Update        | PUT    | `/addresses/1` → `{"label":"New Label","city":"Paris"}` |
| Delete        | DELETE | `/addresses/1` |

## Project structure

```
assignement/
├── README.md
├── requirements.txt
├── logs/
│   └── address_book.log   # Application logs (created at runtime)
├── address_book/
│   ├── __init__.py
│   ├── main.py       # FastAPI app and routes
│   ├── database.py   # SQLite connection and init
│   ├── models.py     # CRUD and distance query
│   ├── schemas.py    # Pydantic request/response
│   └── utils.py      # Haversine distance
└── address_book.db   # Created at runtime
```

## Notes

- No GUI; Swagger at `/docs` is the intended interface for testing.
- Logging: stdout (INFO) and file `logs/address_book.log`.
- Coordinates: latitude -90..90, longitude -180..180; distance in km.
- DELETE returns **204 No Content** on success (no response body).
