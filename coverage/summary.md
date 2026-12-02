## Swagger coverage
**Operations:** 15/19 (78.9%) · **Documented status codes:** 13/32 (40.6%)

| Method | Path | Covered codes | Missing codes | Calls |
|---|---|---|---|---|
| PUT | `/pet` | — | 200, 400, 404, 405 | 2 |
| POST | `/pet` | 200 | 405 | 32 |
| GET | `/pet/findByStatus` | 400 | 200 | 7 |
| GET | `/pet/findByTags` | — | 200, 400 | 0 |
| GET | `/pet/{petId}` | 200, 400, 404 | — | 6 |
| POST | `/pet/{petId}` | — | 405 | 0 |
| DELETE | `/pet/{petId}` | 400 | — | 7 |
| POST | `/pet/{petId}/uploadImage` | — | 200 | 0 |
| GET | `/store/inventory` | 200 | — | 1 |
| POST | `/store/order` | — | 200, 405 | 0 |
| GET | `/store/order/{orderId}` | 404 | 200, 400 | 1 |
| DELETE | `/store/order/{orderId}` | 400 | 404 | 1 |
| POST | `/user` | — | — | 6 |
| POST | `/user/createWithList` | 200 | — | 1 |
| GET | `/user/login` | 200 | 400 | 2 |
| GET | `/user/logout` | — | — | 1 |
| GET | `/user/{username}` | 200, 404 | 400 | 8 |
| PUT | `/user/{username}` | — | — | 1 |
| DELETE | `/user/{username}` | — | 400, 404 | 10 |

**Status codes returned by the service but missing from the spec:**
- PUT `/pet`: 500
- POST `/pet`: 400, 500
- GET `/pet/findByStatus`: 500
- GET `/pet/{petId}`: 500
- DELETE `/pet/{petId}`: 200, 500
- POST `/user`: 200
- GET `/user/logout`: 200
- PUT `/user/{username}`: 200
- DELETE `/user/{username}`: 200
