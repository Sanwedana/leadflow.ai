
from database import create_database, save_lead, get_all_leads

create_database()

save_lead(
    "Test User",
    "test@example.com",
    "9876543210",
    "I want to know about AI automation."
)

print(get_all_leads())
