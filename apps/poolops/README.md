# PoolOps — Pool Service Management on Frappe

## Included features

- Customers and pool sites
- Equipment registry
- Technicians
- Recurring service plans
- Service visits consumables
- Simple invoices and payments status
- Scheduled generation of service visits
- Dashboard API and REST examples
- Script reports
- Roles and permissions
- Automated tests for core validations

## Fast local setup using Bench

```bash
# Inside an existing Frappe bench
cd ~/frappe-bench

# Copy or clone the app into apps/poolops
cp -R /path/to/poolops apps/poolops

# Install Python package into the bench environment
./env/bin/pip install -e apps/poolops

# Install app on your site
bench --site pool.localhost install-app poolops
bench --site pool.localhost migrate
bench --site pool.localhost clear-cache

# Optional demo records
bench --site pool.localhost execute poolops.install.create_demo_data

bench start
```

Open `http://pool.localhost:8000`, log in as Administrator and search for **PoolOps**.

## Create a clean Bench first

Follow Frappe's official installation guide for system dependencies, then:

```bash
bench init frappe-bench --frappe-branch version-15
cd frappe-bench
bench new-site pool.localhost
# Put this project's poolops folder under apps/
./env/bin/pip install -e apps/poolops
bench --site pool.localhost install-app poolops

bench start
```

Use the Frappe branch appropriate to your environment. Do not blindly use a branch in production without compatibility testing.

## Core flow

```text
Pool Customer -> Pool -> Service Plan -> Service Visit -> Pool Invoice
                                    
```

A daily scheduled task creates future visits for active service plans. Completing a visit validates readings and records completion time.

## Roles

- **PoolOps Manager**: full operational access
- **PoolOps Dispatcher**: customer, and scheduling access 
- **PoolOps Technician**: service-visit and equipment access
- **PoolOps Accounts**: invoice access

## API examples

All DocTypes automatically receive Frappe REST endpoints.

```bash
curl -H 'Authorization: token API_KEY:API_SECRET'   'http://pool.localhost:8000/api/resource/Pool%20Customer?fields=["name","customer_name","email"]'
```

Custom dashboard endpoint:

```bash
curl -H 'Authorization: token API_KEY:API_SECRET'   'http://pool.localhost:8000/api/method/poolops.api.get_dashboard_summary'
```

Complete a visit:

```bash
curl -X POST   -H 'Authorization: token API_KEY:API_SECRET'   -H 'Content-Type: application/json'   -d '{"visit_name":"SV-00001","notes":"All checks complete"}'   'http://pool.localhost:8000/api/method/poolops.api.complete_visit'
```

## Tests

```bash
bench --site pool.localhost run-tests --app poolops
```