from core import recommend, print_recommendation

print("║        TRAVEL RECOMMENDATION SYSTEM  —  TEST CASES           ║")


TEST_CASES = [
# (user_id,budget,num_cities,origin_city,     label)
    (1,    2000,  2, "Sao Paulo (SP)",       "Mid-range, 2 cities from Sao Paulo"),
    (399,  5000,  4, "Sao Paulo (SP)",       "High budget, 4 cities — Shirley Blacklock (female)"),
    (10,   1000,  1, "Brasilia (DF)",        "Low budget, 1 city from Brasilia"),
    (20,   3500,  3, "Rio de Janeiro (RJ)",  "Standard, 3 cities from Rio"),
    (50,    600,  2, "Natal (RN)",           "Tight budget from Natal"),
    (700,  4500,  4, "Recife (PE)",          "4 cities from Recife"),
    (1200, 1500,  2, "Salvador (BH)",        "2 cities from Salvador"),
]

for user_id, budget, num_cities, origin, label in TEST_CASES:
    print(f"\n>>> TEST: {label}")
    result = recommend(
        user_id=user_id,
        budget=budget,
        num_cities=num_cities,
        origin_city=origin,
    )
    print_recommendation(result)
