import asyncio
import pandas as pd
from playwright.async_api import async_playwright

async def scrape_quotes():
    """
    Scrapes quotes from quotes.toscrape.com and returns them as a list of dictionaries.
    """
    quotes_data = []
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto("http://quotes.toscrape.com/")

        quotes = await page.query_selector_all(".quote")
        for quote in quotes:
            text_element = await quote.query_selector(".text")
            text = await text_element.inner_text() if text_element else "N/A"
            author_element = await quote.query_selector(".author")
            author = await author_element.inner_text() if author_element else "N/A"
            tags = await quote.query_selector_all(".tag")
            tags_text = [await tag.inner_text() for tag in tags]

            quotes_data.append({
                "Text": text,
                "Author": author,
                "Tags": ", ".join(tags_text)
            })

        await browser.close()
    return quotes_data

async def scrape_and_save_quotes():
    """
    Runs the scraper and saves the data to a CSV file.
    """
    scraped_quotes = await scrape_quotes()
    if scraped_quotes:
        df = pd.DataFrame(scraped_quotes)

        # For the purpose of this demo, we'll map the scraped data to our CSV format.
        # "Text" -> "Job Title", "Author" -> "Company", "Tags" -> "Link"
        df.rename(columns={"Text": "Job Title", "Author": "Company", "Tags": "Link"}, inplace=True)
        df["Date Applied"] = pd.to_datetime('today').strftime("%Y-%m-%d")
        df["Status"] = "Scraped"

        # Reorder columns to match applications.csv
        df = df[["Job Title", "Company", "Date Applied", "Status", "Link"]]

        try:
            # Read existing data and append new data
            existing_df = pd.read_csv("data/applications.csv")
            combined_df = pd.concat([existing_df, df], ignore_index=True)
        except FileNotFoundError:
            combined_df = df

        combined_df.to_csv("data/applications.csv", index=False)
        print("Data successfully scraped and saved to data/applications.csv")
        print(combined_df)
    else:
        print("No quotes were scraped.")


if __name__ == "__main__":
    asyncio.run(main())