import json
import requests
import os
from dotenv import load_dotenv
from geopy import distance
from pprint import pprint
import folium
from flask import Flask


def read_json_file():
    with open('charging_stations_by.json', 'r', encoding="utf-8") as file:
        data = json.load(file)
        return data


def distance_calculation(addres, apikey):
    stations = read_json_file()
    persons_location = get_coordinates(addres, apikey)
    all_station_info = []
    for station in stations:
        station_name = station['name']
        station_coord = station['latitude'], station['longitude']
        dist = distance.distance(persons_location, station_coord).km
        station_info = {
            'title': station_name,
            'latitude': station['latitude'],
            'longitude': station['longitude'],
            'distance': dist
                        }
        all_station_info.append(station_info)
    return all_station_info


def get_coordinates(address, apikey):
    url = "https://geocode-maps.yandex.ru/1.x/"
    params = {
        "apikey": apikey,
        "geocode": address,
        "format": "json"
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    geo_objects = response.json()['response']['GeoObjectCollection']['featureMember']
    
    if not geo_objects:
        return None
    
    location = geo_objects[0]['GeoObject']['Point']['pos']
    longitude, latitude = location.split(" ")

    return latitude, longitude


def create_map(sorted_stations, addres, apikey):
    map = folium.Map(location=(get_coordinates(addres, apikey)))
    for sorted_station in sorted_stations:
        folium.Marker(
            location=[sorted_station['latitude'], sorted_station['longitude']],
            icon=folium.Icon(color="blue"),
        ).add_to(map)
    map.save('map.html')


def drow_map():
    with open('map.html') as file:
        return file.read()


def main():
    load_dotenv()
    addres = input("Где вы находитесь? ")
    apikey = os.getenv("APIKEY")
    
    stations_info = distance_calculation(addres, apikey)
    sorted_stations = sorted(stations_info, key=lambda x: x['distance'])[:15]  

    create_map(sorted_stations, addres, apikey)

    main = Flask(__name__)
    main.add_url_rule('/', 'map', drow_map)
    main.run('0.0.0.0')


if __name__=='__main__':
    main()