# Eye Hospital Billing Analytics & Email Automation

## Project Overview

Eye Hospital Billing Analytics & Email Automation is a Python-based data analytics project designed to process billing records, generate meaningful business insights, and automatically send execution reports through email.

The application uses Pandas for data processing, Plotly for interactive visualizations, and Streamlit for building an interactive dashboard. It also integrates the Brevo API to automate email notifications and execution reports.

The project helps organize billing information, understand revenue patterns, monitor bill counts, and simplify reporting.

## Key Features

- **Billing Data Analysis:** Processes billing records and generates useful analytical insights.
- **Revenue Analysis:** Analyzes date-wise, month-wise, and branch-wise revenue.
- **Bill Count Analysis:** Provides date-wise, month-wise, branch-wise, and status-wise bill counts.
- **Interactive Dashboard:** Displays billing insights through Streamlit.
- **Data Visualization:** Generates interactive charts using Plotly.
- **Email Automation:** Sends automated execution reports using the Brevo API.
- **Error Handling:** Handles execution failures and supports error notifications.
- **Execution Logging:** Maintains logs containing module execution status and runtime details.
- **Docker Support:** Supports containerization using Docker.
- **Cloud Deployment:** Supports Streamlit-based cloud deployment.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data processing and analysis |
| Plotly | Interactive charts and graphs |
| Streamlit | Interactive dashboard |
| Brevo API | Transactional email automation |
| HTML | Email report formatting |
| Docker | Application containerization |
| Git & GitHub | Version control and project hosting |

## Analytics Modules

The project contains eight independent analytics modules:

1. `date_wise_revenue.py` – Analyzes revenue by date.
2. `branch_wise_revenue.py` – Calculates revenue by branch.
3. `highest_sales_return.py` – Analyzes sales and sales returns.
4. `total_bill_count.py` – Calculates the total number of bills.
5. `branch_wise_bill_count.py` – Analyzes bill counts by branch.
6. `month_wise_bill_count.py` – Analyzes monthly bill counts.
7. `status_wise_bill_count.py` – Analyzes bills by status.
8. `date_wise_bill_count.py` – Analyzes daily bill counts.

## Dashboard Visualizations

The Streamlit dashboard provides:

### Revenue Analysis
- Date-wise Revenue Line Chart
- Month-wise Revenue Bar Chart
- Branch-wise Revenue Chart
- Service-wise Revenue Pie Chart
- Status-wise Revenue Donut Chart
- Monthly Revenue Scatter Plot

### Bill Count Analysis
- Date-wise Bill Count Line Chart
- Month-wise Bill Count Bar Chart
- Branch-wise Bill Count Chart
- Status-wise Bill Count Pie Chart
- Service-wise Bill Count Donut Chart
- Daily Bill Count Histogram

### Additional Dashboard Features
- Revenue summary and KPI metrics
- Total bill count and average bill value
- Date range filters
- Branch, status, and service filters
- Branch-wise summary table

## Project Structure

```text
bill_service_item/
│
├── analysis.py
├── billing_data.csv
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
│
├── py_files/
│   ├── common_utils.py
│   ├── date_wise_revenue.py
│   ├── branch_wise_revenue.py
│   ├── highest_sales_return.py
│   ├── total_bill_count.py
│   ├── branch_wise_bill_count.py
│   ├── month_wise_bill_count.py
│   ├── status_wise_bill_count.py
│   └── date_wise_bill_count.py
│
├── json/
│   └── mail.json
│
├── log/
│   └── billing_execution.log
│
└── visualizations/
    └── dashboard.py
```

*Note: Sensitive configuration files and generated logs should be excluded from the public repository.*

## How the Application Works

1. The application reads billing records from a CSV file.
2. Pandas processes and prepares the billing data.
3. Eight independent modules perform different billing analyses.
4. Execution details and module statuses are recorded in log files.
5. Plotly generates interactive charts.
6. Streamlit displays the analytical results through a dashboard.
7. The Brevo API sends an automated execution report.
8. If an execution error occurs, the application handles the error and supports failure notifications.

## Installation and Execution

### 1. Clone the Repository

```bash
git clone https://github.com/dharshini0830/billing-data-analysis-and-mail-automation.git
```

### 2. Navigate to the Project Directory

```bash
cd billing-data-analysis-and-mail-automation
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure Email Settings

The application uses the Brevo API for transactional email delivery.

Configure the following values securely:

- `sender_email`
- `brevo_api_key`
- `receiver_email`

For local execution, use the expected configuration in `json/mail.json`.

For cloud deployment, configure the corresponding environment variables or platform secrets.

**Never upload API keys, passwords, or private credentials to GitHub.**

### 6. Run the Billing Analysis

```bash
python analysis.py
```

### 7. Run the Streamlit Dashboard

```bash
python -m streamlit run visualizations/dashboard.py
```

Open the local URL displayed in the terminal to access the dashboard.

## Docker Deployment

### Build the Docker Image

```bash
docker build -t billing-analytics .
```

### Run the Container

```bash
docker run -p 8501:8501 billing-analytics
```

Open:

```text
http://localhost:8501
```

Ensure the required email configuration is securely provided to the container.

## Cloud Deployment

The Streamlit dashboard can be deployed using Streamlit Community Cloud.

General deployment steps:

1. Push the project to GitHub.
2. Connect the repository to Streamlit Community Cloud.
3. Select `visualizations/dashboard.py` as the main application file.
4. Configure the required secrets.
5. Deploy the application.

## Security Considerations

- Keep API keys and email credentials outside the public repository.
- Add sensitive configuration files to `.gitignore`.
- Use environment variables or deployment secrets.
- Avoid publishing real or confidential billing records.
- Use anonymized or sample data when sharing the project publicly.

## Future Enhancements

- Downloadable analytical reports.
- Additional revenue and billing performance metrics.
- Advanced dashboard filtering.
- Enhanced email report customization.
- Improved dashboard performance and user experience.

## Author

**Dharshini Mary J**

B.Tech – Artificial Intelligence and Data Science

GitHub: [dharshini0830](https://github.com/dharshini0830)
