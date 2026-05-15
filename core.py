import pandas as pd

CITY_ATTRACTIONS = {
    "Aracaju (SE)"       : ["Orla de Atalaia Beach", "Museu da Gente Sergipana",
                             "Praia de Aruana", "Mercado Municipal Thales Ferraz",
                             "Canhao do Sao Francisco"],
    "Brasilia (DF)"      : ["Congresso Nacional", "Catedral Metropolitana",
                             "Palacio da Alvorada", "Parque Nacional de Brasilia",
                             "Museu Nacional", "Torre de TV"],
    "Campo Grande (MS)"  : ["Mercadao Municipal", "Parque das Nacoes Indigenas",
                             "Museu das Culturas Dom Bosco", "Bioparque Pantanal",
                             "Lagoa Itatiaia"],
    "Florianopolis (SC)" : ["Praia de Canasvieiras", "Lagoa da Conceicao",
                             "Forte de Sao Jose da Ponta Grossa", "Praia do Campeche",
                             "Mercado Publico Central", "Pantano do Sul"],
    "Natal (RN)"         : ["Forte dos Reis Magos", "Praia de Ponta Negra",
                             "Dunas de Genipabu", "Morro do Careca",
                             "Museu Cafe Filho"],
    "Recife (PE)"        : ["Praia de Boa Viagem", "Instituto Ricardo Brennand",
                             "Marco Zero", "Parque Dona Lindu",
                             "Museu do Homem do Nordeste", "Rua do Bom Jesus"],
    "Rio de Janeiro (RJ)": ["Cristo Redentor", "Pao de Acucar",
                             "Praia de Copacabana", "Museu Nacional de Belas Artes",
                             "Jardim Botanico", "Lapa"],
    "Salvador (BH)"      : ["Pelourinho", "Elevador Lacerda",
                             "Igreja do Bonfim", "Mercado Modelo",
                             "Praia do Porto da Barra", "Forte de Santo Antonio"],
    "Sao Paulo (SP)"     : ["Parque Ibirapuera", "Museu de Arte de Sao Paulo (MASP)",
                             "Pinacoteca do Estado", "Vila Madalena / Beco do Batman",
                             "Mercadao de Sao Paulo", "Bairro da Liberdade"],
}

# 1.  Data Loading
def load_data(data_dir="data"):
    users   = pd.read_csv(f"{data_dir}/users.csv")
    flights = pd.read_csv(f"{data_dir}/flights.csv")
    hotels  = pd.read_csv(f"{data_dir}/hotels.csv")
    return users, flights, hotels

# 2.  Pre-processing

def build_city_costs(flights_df, hotels_df, origin_city, stay_nights=3):
    city_data   = {}
    price_min   = hotels_df["price"].min()

    for city in sorted(hotels_df["place"].unique()):
        if city == origin_city:
            continue

        # cheapest one-way flight
        routes = flights_df[
            (flights_df["from"] == origin_city) &
            (flights_df["to"]   == city)
        ]
        if routes.empty:
            continue

        cheapest      = routes.loc[routes["price"].idxmin()]
        flight_cost   = round(float(cheapest["price"]), 2)

        #hotel cost
        city_hotels = hotels_df[hotels_df["place"] == city].copy()
        if city_hotels.empty:
            continue

        cheapest_night = city_hotels["price"].min()
        hotel_cost     = round(cheapest_night * stay_nights, 2)


        # attractions
        attractions = CITY_ATTRACTIONS.get(city, [f"{city} Sightseeing"])

        total_cost = round(flight_cost + hotel_cost, 2)

        city_data[city] = {
            "flight_cost"    : flight_cost,
            "hotel_cost"     : hotel_cost,
            "total_cost"     : total_cost,
            "attractions"    : attractions,
            "num_attractions": len(attractions),
            "airline"        : cheapest["agency"],
            "flight_duration": round(float(cheapest["time"]), 1),
            "flight_type"    : cheapest["flightType"],
        }

    return city_data



# 3. Dynamic Programming Knapsack


def dp_city_selection(city_data, budget, num_cities):
    cities = list(city_data.keys())
    n      = len(cities)
    B      = int(round(budget * 100))       # work in cents
    K      = int(num_cities)

    dp     = [[0] * (K + 1) for _ in range(B + 1)]
    choice = [[[False] * (K + 1) for _ in range(B + 1)] for _ in range(n)]

    for i, city in enumerate(cities):
        cost  = int(round(city_data[city]["total_cost"] * 100))
        value = city_data[city]["num_attractions"]

        for b in range(B, cost - 1, -1):
            for k in range(K, 0, -1):
                if dp[b - cost][k - 1] + value > dp[b][k]:
                    dp[b][k] = dp[b - cost][k - 1] + value
                    choice[i][b][k] = True

    # backtrack
    selected = []
    b, k = B, K
    for i in range(n - 1, -1, -1):
        if k > 0 and choice[i][b][k]:
            selected.append(cities[i])
            b -= int(round(city_data[cities[i]]["total_cost"] * 100))
            k -= 1

    total_attractions = dp[B][K]
    total_spent       = round(sum(city_data[c]["total_cost"] for c in selected), 2)

    return selected, total_attractions, total_spent


# 4.  Main Recommendation Function

def recommend(user_id, budget, num_cities,
              origin_city="Sao Paulo (SP)", stay_nights=3,
              data_dir="data"):
    users, flights, hotels = load_data(data_dir)

    #validate user
    user_row = users[users["code"] == user_id]
    if user_row.empty:
        return {"error": f"User {user_id} not found. Valid range: 0–{users['code'].max()}."}
    user = user_row.iloc[0]

    #validate origin
    valid_cities = sorted(hotels["place"].unique())
    if origin_city not in valid_cities:
        return {"error": f"Origin '{origin_city}' not in dataset. "
                         f"Choose from: {valid_cities}"}

    # build cost model
    city_data = build_city_costs(flights, hotels, origin_city, stay_nights)
    if not city_data:
        return {"error": f"No reachable destinations from {origin_city}."}

    #affordability
    affordable = {c: v for c, v in city_data.items() if v["total_cost"] <= budget}
    if not affordable:
        return {"error": f"Budget too low."}

    #DP selection
    selected, total_attractions, total_spent = dp_city_selection(
        affordable, budget, num_cities
    )
    if not selected:
        return {"error": "Could not fit any cities within budget (DP)."}

    #build output
    details = []
    for city in selected:
        cd = city_data[city]
        details.append({
            "city"           : city,
            "flight_cost"    : cd["flight_cost"],
            "hotel_cost"     : cd["hotel_cost"],
            "total_cost"     : cd["total_cost"],
            "airline"        : cd["airline"],
            "flight_type"    : cd["flight_type"],
            "flight_duration": cd["flight_duration"],
            "attractions"    : cd["attractions"],
            "num_attractions": cd["num_attractions"],
        })

    return {
        "user_id"           : user_id,
        "user_name"         : user["name"],
        "user_gender"       : user["gender"],
        "user_age"          : int(user["age"]),
        "user_company"      : user["company"],
        "origin_city"       : origin_city,
        "budget"            : budget,
        "stay_nights"       : stay_nights,
        "recommended_cities": selected,
        "total_cost"        : total_spent,
        "remaining_budget"  : round(budget - total_spent, 2),
        "total_attractions" : total_attractions,
        "details"           : details,
    }


def print_recommendation(result):
    if "error" in result:
        print(f"\n  [ERROR] {result['error']}")
        return

    print("\n" + "=" * 62)
    print(f"  TRAVEL RECOMMENDATION  —  {result['user_name']}  (ID {result['user_id']})")
    print("=" * 62)
    print(f"  Gender   : {result['user_gender'].capitalize()}")
    print(f"  Age      : {result['user_age']}")
    print(f"  Company  : {result['user_company']}")
    print(f"  Origin   : {result['origin_city']}")
    print(f"  Budget   : ${result['budget']:,.2f}")
    print(f"  Stay     : {result['stay_nights']} nights per city")
    print(f"  Spent    : ${result['total_cost']:,.2f}")
    print(f"  Remaining: ${result['remaining_budget']:,.2f}")
    print(f"  Total Attractions Covered: {result['total_attractions']}")
    print("-" * 62)

    for i, d in enumerate(result["details"], 1):
        print(f"\n  [{i}] {d['city'].upper()}")
        print(f"         {d['airline']}  |  {d['flight_type']}  "
              f"|  ${d['flight_cost']:,.2f}  |  {d['flight_duration']}h")
        print(f"|  ${d['hotel_cost']:,.2f}  ({result['stay_nights']} nights)")
        print(f"         ${d['total_cost']:,.2f} total for this city")
        print(f"         Attractions ({d['num_attractions']}):")
        for a in d["attractions"]:
            print(f"            • {a}")

    print("\n" + "=" * 62 + "\n")


