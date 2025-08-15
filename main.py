from fastapi import FastAPI, HTTPException
from bs4 import BeautifulSoup
import aiohttp
import asyncio
from typing import List

app = FastAPI()

discounted_games = []

async def fetch_discounted_games():
    url = "https://store.steampowered.com/search/?specials=1"
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    soup = BeautifulSoup(await response.text(), "html.parser")
                    game_divs = soup.find_all("div", class_="responsive_search_name_combined")
                    games = []
                    for div in game_divs:
                        title = div.find("span", class_="title").get_text(strip=True)
                        discount_pct = div.find("div", class_="discount_pct").get_text(strip=True)
                        original_price = div.find("div", class_="discount_original_price").get_text(strip=True)
                        final_price = div.find("div", class_="discount_final_price").get_text(strip=True)
                        games.append({
                            "game_title": title,
                            "discount_percentage": discount_pct,
                            "original_price": original_price,
                            "discounted_price": final_price
                        })
                    return games
                else:
                    raise HTTPException(status_code=500, detail="Error fetching Steam store page")
    except aiohttp.ClientError:
        raise HTTPException(status_code=500, detail="Error fetching Steam store page")

async def update_discounted_games():
    while True:
        print("asyncio: waiting to fetch Steam's store page")
        await asyncio.sleep(10)
        print("asyncio: Successfully fetch Steam's discounted games")
        refreshed_games = await fetch_discounted_games()
        if refreshed_games:
            discounted_games.clear()
            discounted_games.extend(refreshed_games)

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(update_discounted_games())

@app.get("/get-discounted-steam-games/", response_model=List[dict])
async def get_discounted_games_api():
    if not discounted_games:
        raise HTTPException(status_code=404, detail="No discounted Steam games found")
    return discounted_games
