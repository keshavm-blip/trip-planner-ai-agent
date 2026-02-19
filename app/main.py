from tools.osm_tools import search_pois

def test_osm():
    pois = search_pois("Paris", "history")
    print(pois[:5])

if __name__ == "__main__":
    test_osm()
