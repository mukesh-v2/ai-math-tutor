from urllib.parse import quote_plus

# Replace with your actual password
password = "mukesh@0144"
encoded = quote_plus(password)

print(f"Original password: {password}")
print(f"Encoded password: {encoded}")
