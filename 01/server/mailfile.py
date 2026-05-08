import pandas as pd

# Create sample data
data = {
    'Email': [
        'john.doe@example.com',
        'jane.smith@example.com',
        'bob.johnson@example.com',
        'alice.williams@example.com',
        'charlie.brown@example.com',
        'diana.prince@example.com',
        'edward.norton@example.com',
        'fiona.green@example.com',
        'george.harris@example.com',
        'hannah.montana@example.com'
    ],
    'Name': [
        'John Doe',
        'Jane Smith',
        'Bob Johnson',
        'Alice Williams',
        'Charlie Brown',
        'Diana Prince',
        'Edward Norton',
        'Fiona Green',
        'George Harris',
        'Hannah Montana'
    ]
}

# Create DataFrame
df = pd.DataFrame(data)

# Save to Excel
df.to_excel('recipients.xlsx', index=False)

print("✅ Sample file 'recipients.xlsx' created with 10 email addresses")