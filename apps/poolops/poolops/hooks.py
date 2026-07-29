app_name = "poolops"
app_title = "PoolOps"
app_publisher = "PoolOps Learning Project"
app_description = "Pool service management for small businesses"
app_email = "dev@example.com"
app_license = "MIT"

required_apps = []

scheduler_events = {
    "daily": [
        "poolops.tasks.generate_upcoming_service_visits",
        "poolops.tasks.mark_overdue_visits",
    ]
}

doc_events = {
    "Service Visit": {
        "on_update": "poolops.events.service_visit_on_update",
    }
}

after_install = "poolops.install.after_install"
