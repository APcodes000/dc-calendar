import requests
from ics import Calendar, Event
from flask import Flask, Response

app = Flask(__name__)

API_KEY = "xcND4ZmIgRq0AJGPtgcvCBDIViXn6xxG"

def fetch_dc_events():
    url = "https://app.ticketmaster.com/discovery/v2/events.json"
    params = {
        "apikey": "xcND4ZmIgRq0AJGPtgcvCBDIViXn6xxG",
        "city": "Washington",
        "stateCode": "DC",
        "size": 50,
        "classificationName": "sports,music"
    }
    response = requests.get(url, params=params)
    data = response.json()
    return data.get("_embedded", {}).get("events", [])

def build_calendar(events):
    cal = Calendar()

    for item in events:
        e = Event()
        e.name = item.get("name", "DC Event")

        dates = item.get("dates", {}).get("start", {})
        datetime_str = dates.get("dateTime")
        if datetime_str:
            e.begin = datetime_str
        else:
            date_str = dates.get("localDate", "2025-01-01")
            e.begin = date_str
            e.make_all_day()

        venues = item.get("_embedded", {}).get("venues", [])
        if venues:
            venue = venues[0]
            e.location = venue.get("name", "") + ", " + venue.get("address", {}).get("line1", "")

        e.url = item.get("url", "")
        e.description = f"Tickets: {item.get('url', 'N/A')}"

        cal.events.add(e)

    return cal

@app.route("/dc-events.ics")
def serve_calendar():
    events = fetch_dc_events()
    cal = build_calendar(events)
    return Response(
        "".join(cal),
        mimetype="text/calendar",
        headers={"Content-Disposition": "attachment; filename=dc_events.ics"}
    )

if __name__ == "__main__":
    app.run(debug=True)