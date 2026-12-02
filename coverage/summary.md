## Swagger coverage
**Operations:** 12/19 (63.2%) · **Documented status codes:** 7/45 (15.6%)

| Method | Path | Covered codes | Missing codes | Calls |
|---|---|---|---|---|
| PUT | `/pet` | — | 200, 400, 404, 422 | 2 |
| POST | `/pet` | 400 | 200, 422 | 39 |
| GET | `/pet/findByStatus` | 400 | 200 | 7 |
| GET | `/pet/findByTags` | — | 200, 400 | 0 |
| GET | `/pet/{petId}` | 400 | 200, 404 | 4 |
| POST | `/pet/{petId}` | — | 200, 400 | 0 |
| DELETE | `/pet/{petId}` | 400 | 200 | 1 |
| POST | `/pet/{petId}/uploadImage` | — | 200, 400, 404 | 0 |
| GET | `/store/inventory` | 200 | — | 1 |
| POST | `/store/order` | — | 200, 400, 422 | 0 |
| GET | `/store/order/{orderId}` | 404 | 200, 400 | 1 |
| DELETE | `/store/order/{orderId}` | 400 | 200, 404 | 1 |
| POST | `/user` | — | 200 | 12 |
| POST | `/user/createWithList` | — | 200 | 2 |
| GET | `/user/login` | — | 200, 400 | 0 |
| GET | `/user/logout` | — | 200 | 0 |
| GET | `/user/{username}` | — | 200, 400, 404 | 2 |
| PUT | `/user/{username}` | — | 200, 400, 404 | 0 |
| DELETE | `/user/{username}` | — | 200, 400, 404 | 2 |

**Status codes returned by the service but missing from the spec:**
- PUT `/pet`: 500
- POST `/pet`: 500
- GET `/pet/findByStatus`: 500
- GET `/pet/{petId}`: 500
- POST `/user`: 500
- POST `/user/createWithList`: 500
- GET `/user/{username}`: 500
- DELETE `/user/{username}`: 500
