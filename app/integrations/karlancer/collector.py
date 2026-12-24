from playwright.async_api import Page

from app.core.exceptions import KarlancerParsingError

class KarlancerCollector:

    async def collect_projects(self, page: Page) -> list[dict]:
        await page.goto("https://www.karlancer.com")

        await page.get_by_role(
            "link",
            name="پروژه‌ها",
            exact=True
        ).click()

        await page.locator(".setting-custom").click()

        await page.get_by_role(
            "radio",
            name="مهارت‌های من پروژه‌های مرتبط با مهارت‌های ثبت شده شما"
            ).click()


        await page.locator(
            ".checkmark.d-20px"
        ).first.check()

        projects = page.locator(
            "app-sidebar-project-card > .hover-top-0 > .bg-white.br-9"
        )

        count = await projects.count()

        projects_list = []

        for i in range(count):
            project = projects.nth(i)

            try:
                await project.locator(".view-project").click()

                title = await project.locator("h4.fs-18").inner_text()

                budget = await project.locator(".mt-10.fs-15 .fs-16").nth(0).inner_text()

                duration = await project.locator(".mt-10.fs-15 .fs-16").nth(1).inner_text()

                created_at = await project.locator(".title .bg-39-color").inner_text()

                description = await project.locator(".two-line-ellipsis > div").inner_text()

                link = project.locator(
                    'a[href^="/projects/"]'
                )

                if await link.count() == 0:
                    raise KarlancerParsingError(
                        f"Project URL not found at index {i}"
                    )

                project_url = await link.evaluate(
                    "(element) => element.href"
                )

                project_data = {
                    "title": title.strip(),
                    "budget": budget.strip(),
                    "duration": duration.strip(),
                    "created_at": created_at.strip(),
                    "description": description.strip(),
                    "project_url": project_url,
                }

                projects_list.append(project_data)

            finally:
                if i < count - 1:
                    await page.locator(".icon-carousel-arrow-left.icon-primary").click()

        return projects_list
