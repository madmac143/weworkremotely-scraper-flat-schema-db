import asyncio
from playwright.async_api import async_playwright
from db_utils import init_db, insert_jobs


# Helper function to extract text from a locator without timing out on ads or missing elements
async def safe_text(locator):
    try:
        return (await locator.text_content(timeout=1000) or "").strip()
    except:
        return ""


# Main async function to scrape We Work Remotely homepage
async def scrape_weworkremotely():
    # List to collect all job dictionaries to insert in batches
    all_jobs = []

    async with async_playwright() as p:
        # Launch a headless Chromium browser
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()

        # Navigate to the main remote jobs page
        await page.goto("https://weworkremotely.com/remote-jobs", wait_until="domcontentloaded")

        # Grab all the remote job categories
        sections = await page.locator("section.jobs").all()
        print(f"[DEBUG] Found {len(sections)} category sections on homepage")

        # CSS selectors for job details
        JOB_CARD_SEL = "li[class*='listing']"
        TITLE_SEL = "span.title, h3"
        COMPANY_SEL = "p.new-listing__company-name"
        LOCATION_SEL = "p.new-listing__company-headquarters"
        REL_URL_SEL = "a.listing-link--unlocked"

        # Job counts per category dictionary
        category_counts = {}

        # Loop through each category section on the homepage
        for section in sections:
            # Extract category name from heading
            category_name = (await section.locator("h2").text_content() or "").strip()
            print(f"[DEBUG] Category: {category_name}")

            # Check if this category has a "View all" link
            link = section.locator("li.view-all a")
            has_link = await link.count() > 0
            print(f"[DEBUG] Has 'View all' link? {has_link}")

            # Counter for jobs in this category
            job_count = 0

            if has_link:
                # Navigate to the full category page
                href = await link.get_attribute("href")
                category_url = f"https://weworkremotely.com{href}"
                print(f"[DEBUG] Navigating to {category_url}")
                await page.goto(category_url, wait_until="domcontentloaded")

                # Collect all job cards on the category page
                jobs = await page.locator(JOB_CARD_SEL).all()
                print(f"[DEBUG] Found {len(jobs)} jobs on {category_name} page")

                # Extract job details from each card
                for job in jobs:
                    title = await safe_text(job.locator(TITLE_SEL))
                    company = await safe_text(job.locator(COMPANY_SEL))
                    location = await safe_text(job.locator(LOCATION_SEL))

                    # Skip ads or cards without a job link
                    link_locator = job.locator(REL_URL_SEL)
                    if await link_locator.count() == 0:
                        continue

                    # Build the job's full URL
                    rel_url = await link_locator.first.get_attribute("href")
                    full_url = f"https://weworkremotely.com{rel_url}" if rel_url else None

                    # Build a dictionary for this job and add it to the list
                    job_data = {
                        "title": title,
                        "company": company,
                        "location": location,
                        "url": full_url,
                        "source": "We Work Remotely",
                        "category": category_name
                    }
                    all_jobs.append(job_data)

                    # Print job details for debugging and increment counter
                    print(f" - {title} @ {company} ({location} -> {full_url})")
                    job_count += 1

                # Return to homepage for the next category
                await page.goto("https://weworkremotely.com/remote-jobs", wait_until="domcontentloaded")

            else:
                # Homepage only categories (no "View all" link)
                jobs = await section.locator(JOB_CARD_SEL).all()
                print(f"[DEBUG] Found {len(jobs)} inline jobs for {category_name}")

                # Extract job details from each card
                for job in jobs:
                    title = await safe_text(job.locator(TITLE_SEL))
                    company = await safe_text(job.locator(COMPANY_SEL))
                    location = await safe_text(job.locator(LOCATION_SEL))

                    # Skip ads or cards without a job link
                    link_locator = job.locator(REL_URL_SEL)
                    if await link_locator.count() == 0:
                        continue

                    # Build the job's full URL
                    rel_url = await link_locator.first.get_attribute("href")
                    full_url = f"https://weworkremotely.com{rel_url}" if rel_url else None

                    # Build a dictionary for this job and add it to the list
                    job_data = {
                        "title": title,
                        "company": company,
                        "location": location,
                        "url": full_url,
                        "source": "We Work Remotely",
                        "category": category_name
                    }
                    all_jobs.append(job_data)

                    # Print job details for debugging and increment counter
                    print(f" - {title} @ {company} ({location} -> {full_url})")
                    job_count += 1

            # Save job count for this category
            category_counts[category_name] = job_count

        # Close the browser when done
        await browser.close()

        # Print a summary of results
        print("\n========== SCRAPE SUMMARY ==========")
        total_jobs = 0
        for cat, count in category_counts.items():
            print(f"{cat}: {count} jobs scraped")
            total_jobs += count
        print(f"TOTAL: {total_jobs} jobs scraped across {len(category_counts)} categories")
        print("====================================")

    # Insert all jobs into the database in one batch
    insert_jobs(all_jobs)
    print(f"[DB] Inserted {len(all_jobs)} jobs into the database")

 
# Run the scraper when script is executed directly
if __name__ == "__main__":
    # Initialize database
    init_db()
    # Run scraper
    asyncio.run(scrape_weworkremotely())
