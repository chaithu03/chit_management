# Chit Fund Management System

A robust backend system for managing **Fixed Value Chit Funds**. This system allows organizers to manage multiple chits, track member contributions, and automate payout schedules.

## 🏦 What is this Chit Fund System?
This application models a **Fixed Chit** scheme where:
-   **Fixed Value**: Each chit fund has a total fixed pot value (e.g., ₹1,00,000).
-   **Fixed Contribution**: Members contribute a fixed monthly amount (e.g., ₹5,000).
-   **Fixed Duration**: The chit runs for a set number of months (e.g., 20 months).
-   **Guaranteed Payout**: Every member receives exactly one payout during the cycle.

## 🔄 How It Works
1.  **Creation**: Organizer creates a chit template with defined monthly payouts.
    -   *Example*: Month 1 pays ₹80,000 ... Month 20 pays ₹1,20,000.
2.  **Collection**: Every month, all members pay their contribution (e.g., 20 members * ₹5,000 = ₹1,00,000 collected).
3.  **Payout**: The organizer assigns the "Lift" (Payout) to one member for that month.
    -   Members can request a preferred month (`preferred_lift_month`).
    -   Organizer has final authority to assign the lift via the API.

## 🚀 Key Features
-   **Flexible Configuration**: Define any monthly contribution amount and duration per chit.
-   **Role-Based Access**:
    -   **Organizers**: Create chits, manage members, record payments, assign payouts.
    -   **Members**: View their own payment history, assigned chit details, and outstanding dues.
-   **Reporting**: Real-time overview of total collected vs. distributed funds.
-   **Notifications**: Automated alerts for payments received and lifts assigned.

## 🛠️ Usage
Refer to [API_EXAMPLES.md](./API_EXAMPLES.md) for detailed cURL and Python examples on how to interact with the system.

### Quick Start Scenario (₹1L Chit)
1.  Create Organizer.
2.  Create Template (20 months, ₹5k/month contribution).
3.  Start Chit "January 2025".
4.  Add 20 Members.
5.  Record Payments for Month 1.
6.  Assign Payout for Month 1 (e.g., ₹80,000).
