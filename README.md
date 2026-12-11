# Billing Analytics and Mail Automation

## Project Overview

Billing Analytics and Mail Automation is a Python-based project designed to analyze billing data, generate meaningful visualizations, and automatically send email notifications about the execution status.

The project processes billing data using Pandas, generates analytical charts using Matplotlib, and provides an interactive dashboard using Streamlit. Docker is used to containerize the application for easier deployment and sharing.

## Features

- **Billing Data Analysis:** Processes billing data and generates useful analytical insights.
- **Data Visualization:** Creates charts and graphical reports using Matplotlib.
- **Interactive Dashboard:** Displays billing analytics through a Streamlit dashboard.
- **Email Automation:** Sends email notifications when the analysis starts, completes, or encounters an error.
- **Error Handling:** Handles execution errors and sends failure notifications.
- **Execution Logging:** Maintains execution logs for monitoring application activity.
- **Docker Support:** Packages the application into a Docker image.
- **Cloud Deployment:** Supports deployment through Render.

## Technologies Used

- Python
- Pandas
- Matplotlib
- Streamlit
- Docker
- HTML (for email formatting)
- Git and GitHub
- Render

## Project Structure

```text
bill_service_item/
│
├── analysis.py
├── billing_data.csv
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .dockerignore
│
├── py_files/
│   ├── __init__.py
│   └── common_utils.py
│
├── log/
│   └── billing_execution.log
│
├── json/
│   └── mail.json
│
└── visualizations/
    ├── dashboard.py
    ├── visualizations.py
    └── generated_charts/
```

## How It Works

1. The application reads billing data from the CSV file.
2. Python processes and analyzes the billing information.
3. Pandas is used for data manipulation and analysis.
4. Matplotlib generates analytical charts.
5. Streamlit displays the results through an interactive dashboard.
6. Email automation sends execution status notifications.
7. Execution details and errors are maintained in log files.

## Installation and Execution

### 1. Clone the Repository

```bash
git clone https://github.com/dharshini0830/billing-data-analysis-and-mail-automation.git
```

### 2. Navigate to the Project Directory

```bash
cd billing-data-analysis-and-mail-automation
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Email Settings

Configure your email credentials securely using the application's expected configuration.

Do not upload email passwords or app passwords to GitHub.

### 5. Run the Streamlit Dashboard

```bash
streamlit run visualizations/dashboard.py
```

## Docker Deployment

### Build Docker Image

```bash
docker build -t billing-analytics .
```

### Run Docker Container

```bash
docker run -p 8501:8501 billing-analytics
```

Open the application in your browser:

```text
http://localhost:8501
```

## Cloud Deployment

The application can be deployed on Render using a Docker-based Web Service.

1. Push the project to GitHub.
2. Connect the GitHub repository to Render.
3. Select Docker as the runtime.
4. Configure the required environment variables or secret files.
5. Deploy the application.

## Security

- Email credentials should be stored securely.
- Sensitive configuration files must not be committed to GitHub.
- Use environment variables or Render secret files for deployment credentials.

## Future Enhancements

- Additional billing performance metrics.
- More interactive dashboard filters.
- Downloadable analytical reports.
- Improved email notification templates.
- Enhanced dashboard design.

## Author

**Dharshini Mary J**

B.Tech – Artificial Intelligence and Data Science
