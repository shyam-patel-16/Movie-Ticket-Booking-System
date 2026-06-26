### Movie Tickets

Movie Tickets

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch version-16
bench install-app movie_tickets
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/movie_tickets
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade
### CI

This app can use GitHub Actions for CI. The following workflows are configured:

- CI: Installs this app and runs unit tests on every push to `develop` branch.
- Linters: Runs [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules) and [pip-audit](https://pypi.org/project/pip-audit/) on every pull request.


### License

mit

## Data Migration Patches

### Patch 1 – Recalculate Show Seat Counts
- Recalculated `booked_seats` using confirmed bookings.
- Updated `available_seats = total_seats - booked_seats`.

### Patch 2 – Set Movie Slugs
- Generated slug from movie title where slug was empty.

### Patch 3 – Populate Booking Source
- Updated all existing Ticket Bookings having empty booking_source.
- Default value set to **Counter**.

## Verification

- Ran `bench migrate`
- Verified Show seat counts.
- Verified Movie slugs.
- Verified Booking Source values.