## Inventory Management Microservice

#### Deployment Steps

1. Run `make docker-up` to build and start the containers.
2. Access the api at `http://localhost:8000/docs` to view the api documentation.
3. Run `make docker-test` to run the tests.
4. Run `make docker-down` to stop and remove the containers.

Note: The docker compose is setup with some demo creds hardcoded for db access. Should be moved to .env file in production.

Design Decisions:

1. Opted in for async model for better performance and scalability.
2. Used poetry for virtual environment management.
3. Implemented base service for CRUD operations.
4. Implemented a base model for easy tracking of created_at, updated_at and deleted_at.
5. Implemented soft delete for data integrity.
6. Used pydantic for data validation and serialization.
7. Used pytest for testing.
8. Focused on db first concurrency and async operations (for order placing).
9. Skipped pagination due to time constraints.
