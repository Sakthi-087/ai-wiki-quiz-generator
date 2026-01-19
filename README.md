# AI Wiki Quiz Generator

## Overview
The AI Wiki Quiz Generator is a web application that allows users to generate quizzes based on Wikipedia articles. It consists of a frontend built with React and a backend developed in Python.

## Setup

### Prerequisites
- Node.js (for frontend)
- Python 3.x (for backend)
- pip (Python package installer)

### Frontend Setup
1. Navigate to the frontend directory:
    ```bash
    cd d:/ai-wiki-quiz-generator/frontend
    ```
2. Install dependencies:
    ```bash
    npm install
    ```
3. Start the development server:
    ```bash
    npm run dev
    ```

### Backend Setup
1. Navigate to the backend directory:
    ```bash
    cd d:/ai-wiki-quiz-generator/backend
    ```
2. Create a virtual environment (optional but recommended):
    ```bash
    python -m venv venv
    ```
3. Activate the virtual environment:
    - On Windows:
      ```bash
      venv\Scripts\activate
      ```
4. Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
5. Set up environment variables by creating a `.env` file in the backend directory.

## Endpoints

### Quiz Generation
- **POST** `/api/generate`
  - Description: Generates a quiz based on the provided Wikipedia article.
  - Request Body:
     ```json
     {
        "article": "Wikipedia Article Title"
     }
     ```

### Quiz History
- **GET** `/api/history`
  - Description: Retrieves the history of generated quizzes.

## Testing Steps
1. Ensure both frontend and backend servers are running.
2. Use a tool like Postman or cURL to test the API endpoints.
3. For frontend testing, navigate to `http://localhost:3000` in your web browser.

## License
This project is licensed under the MIT License.

## Contributing
Feel free to submit issues or pull requests for improvements.

## Contact
For any questions, please reach out to the project maintainers.
