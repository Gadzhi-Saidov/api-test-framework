## Swagger coverage
**Operations:** 19/19 (100%) · **Documented status codes:** 20/32 (62.5%)

| Method | Path | Covered codes | Missing codes | Calls |
|---|---|---|---|---|
| PUT | `/pet` | 200, 404 | 400, 405 | 2 |
| POST | `/pet` | 200 | 405 | 20 |
| GET | `/pet/findByStatus` | 200, 400 | — | 5 |
| GET | `/pet/findByTags` | 200 | 400 | 1 |
| GET | `/pet/{petId}` | 200, 400, 404 | — | 8 |
| POST | `/pet/{petId}` | — | 405 | 1 |
| DELETE | `/pet/{petId}` | 400 | — | 19 |
| POST | `/pet/{petId}/uploadImage` | 200 | — | 1 |
| GET | `/store/inventory` | 200 | — | 1 |
| POST | `/store/order` | 200 | 405 | 6 |
| GET | `/store/order/{orderId}` | 200, 404 | 400 | 3 |
| DELETE | `/store/order/{orderId}` | 400 | 404 | 7 |
| POST | `/user` | — | — | 6 |
| POST | `/user/createWithList` | 200 | — | 1 |
| GET | `/user/login` | 200 | 400 | 2 |
| GET | `/user/logout` | — | — | 1 |
| GET | `/user/{username}` | 200, 404 | 400 | 8 |
| PUT | `/user/{username}` | — | — | 1 |
| DELETE | `/user/{username}` | — | 400, 404 | 10 |

**Status codes returned by the service but missing from the spec:**
- POST `/pet`: 400
- POST `/pet/{petId}`: 200
- DELETE `/pet/{petId}`: 200
- DELETE `/store/order/{orderId}`: 200
- POST `/user`: 200
- GET `/user/logout`: 200
- PUT `/user/{username}`: 200
- DELETE `/user/{username}`: 200
