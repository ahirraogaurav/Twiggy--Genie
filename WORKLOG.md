# Twiggy Genie Development Worklog

## Day 1 - 23 December 2026

### Task 1.1: Project Foundation

Objective:
Understand the project requirements and initialize
the development repository.
### Status

Completed.

### Verification

- Project requirements understood.
- Git repository initialized.
- README created.
- Development worklog created.
- Gitignore configured.
- Understanding check completed: 3/4.

### Learning Improvement

When no suitable food is found, the system should
return a meaningful response without violating
user constraints or inventing results.

### Concepts Learned

- Structured and unstructured data
- Acceptance criteria
- Separation of AI and business logic
- Git version control

### Design Decisions

- Python and FastAPI for backend development
- PostgreSQL for persistent storage
- MCP for AI tool integration
- Deterministic validation for safety rules

### Failure Scenarios to Test

- Invalid input
- Empty search results
- AI provider failure
- Database failure
- Unauthorized requests

### FastAPI Foundation

- Created an isolated Python virtual environment.
- Installed project dependencies.
- Created the FastAPI application and health endpoint.
- Tested successful requests, unknown endpoints and invalid methods.
- Result: 3 tests passed in 0.30 seconds.
- Dependency check: No broken requirements found.
- Known issue: Starlette TestClient deprecation warning.
- AI assistance: Concept explanations, implementation guidance
  and test design.

### Dataset Loading and Validation

Implemented:
- JSON dataset loading.
- Dictionary-based restaurant and dish indexing.
- Duplicate ID detection.
- Restaurant relationship validation.
- Custom catalogue exceptions.

Failures encountered:
1. Used records instead of record inside isinstance().
   Fixed the variable to validate individual records.
2. Incorrect missing-file test and error messages.
   Separated missing-file and empty-data tests.
3. Used json.dump() instead of json.dumps().
   Corrected JSON string conversion.
4. Case-sensitive exception message mismatch.
   Standardized the error messages.

Testing progress:
- First run: 5/8 passed.
- Second run: 8/9 passed.
- Final run: 9/9 passed in 0.34 seconds.

AI assistance:
- Concept explanations and implementation guidance.
- Traceback analysis and debugging guidance.
- Test design and review.

Known issue:
- Starlette TestClient deprecation warning remains.
### Data Models and Field Validation

Implemented:
- Pydantic Restaurant, Dish and Profile models.
- Diet, city, price, rating and budget validation.
- Allergen normalization.
- Required allergen information.
- Exclusion of untrusted restaurant descriptions.

Failures encountered:
- Incorrect lowercase field import from Pydantic.
  Fixed the import to use Field.
- Restaurant schema mismatch: open_hour vs open_hours.
  Corrected the model to match the dataset.

Verification:
- 120 restaurants validated.
- 3000 dishes validated.
- 21 tests passed in 0.40 seconds.
- No failed tests.
- Existing TestClient deprecation warning remains.

AI assistance:
- Model design, validation concepts, test design
  and debugging guidance.
### PostgreSQL Database

Implemented:
- Separate PostgreSQL database connection.
- Environment-based database configuration.
- Six database tables and supporting indexes.
- Primary keys, foreign keys and check constraints.
- Repeated initialization support.

Failure scenarios tested:
- Missing DATABASE_URL.
- Simulated database connection failure.
- Invalid cart user.
- Invalid cart quantity.
- Duplicate cart item.

Verification:
- Database connection successful.
- All six tables created.
- 28 tests passed in 13.89 seconds.
- Test transactions rolled back.

AI assistance:
- Database architecture guidance.
- SQL schema design.
- Failure testing and implementation guidance.
### Authentication and Profile Management

Implemented:
- Argon2 password hashing.
- Hashed bearer tokens with expiration.
- User signup and login.
- Mandatory competition evaluation token endpoint.
- Authenticated profile retrieval and updates.
- Separate profiles for each user.
- Authentication and database error handling.

Verified failure scenarios:
- Incorrect passwords.
- Duplicate email registration.
- Missing authentication token.
- Invalid authentication token.
- Expired authentication token.
- Invalid evaluation profile.
- Simulated database outage.

Final verification:
- Total tests: 43
- Passed: 43
- Failed: 0
- Execution time: 81.56 seconds

AI assistance:
- Architecture and concept explanations.
- Implementation guidance.
- Debugging support.
- Security and test design review.

Remaining limitations:
- Commerce search and cart operations not implemented yet.
- Order confirmation and lifecycle pending.
- MCP server and Genie agent pending.
- Production rate limiting not implemented.
- TestClient deprecation warning remains.

### Status

In progress.

### Verification

Pending.