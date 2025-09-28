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

async def scrape_jobs():
    """
    Runs the scraper and returns a DataFrame of scraped jobs.
    """
    scraped_quotes = await scrape_quotes()
    if scraped_quotes:
        df = pd.DataFrame(scraped_quotes)
        # Map scraped data to our desired job application format
        df.rename(columns={
            "Text": "Job_Title",
            "Author": "Company",
            "Tags": "Job_URL"
        }, inplace=True)
        df["Status"] = "New"
        df["Date_Found"] = pd.to_datetime('today').strftime("%Y-%m-%d")
        # Keep only the relevant columns
        return df[["Job_Title", "Company", "Job_URL", "Status", "Date_Found"]]
    return pd.DataFrame()

async def main():
    """
    Main function to test the scraper.
    """
    scraped_data = await scrape_jobs()
    if not scraped_data.empty:
        print("Scraped jobs:")
        print(scraped_data)
    else:
        print("No jobs were scraped.")

if __name__ == "__main__":
    asyncio.run(main())