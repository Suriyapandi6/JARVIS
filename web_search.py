import requests
import re
import base64
from html import unescape
from urllib.parse import urlparse, parse_qs


BING_URL = "https://www.bing.com/search"


def clean_text(text):

    text = unescape(text)

    text = re.sub(
        r"<[^>]+>",
        "",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def decode_bing_url(url):

    try:

        url = unescape(url)

        # Bing tracking URL normally contains:
        #
        # u=a1<base64-data>
        #
        parsed = urlparse(url)

        query = parse_qs(
            parsed.query
        )

        if "u" in query:

            encoded = query["u"][0]

            if encoded.startswith("a1"):

                encoded = encoded[2:]

                # Bing uses URL-safe base64
                padding = "=" * (
                    (-len(encoded)) % 4
                )

                encoded += padding

                decoded = base64.urlsafe_b64decode(
                    encoded
                ).decode(
                    "utf-8",
                    errors="ignore"
                )

                if decoded.startswith("http"):

                    return decoded

        return url

    except Exception:

        return url


def search_web(query, max_results=5):

    try:

        headers = {

            "User-Agent":
                "Mozilla/5.0 "
                "(Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 "
                "(KHTML, like Gecko) "
                "Chrome/151.0.0.0 "
                "Safari/537.36",

            "Accept":
                "text/html,application/xhtml+xml,"
                "application/xml;q=0.9,image/avif,"
                "image/webp,*/*;q=0.8",

            "Accept-Language":
                "en-US,en;q=0.9"

        }


        params = {

            "q":
                query,

            "count":
                max_results

        }


        response = requests.get(

            BING_URL,

            params=params,

            headers=headers,

            timeout=20

        )


        print(
            f"Bing status: {response.status_code}"
        )


        if response.status_code != 200:

            print(
                "Bing search failed:",
                response.status_code
            )

            return []


        html = response.text


        results = []


        # ------------------------------------------------
        # Find every h2 result.
        #
        # This is more reliable than trying to extract
        # the entire b_algo <li> block.
        # ------------------------------------------------

        result_matches = re.finditer(

            r'<h2[^>]*>\s*'
            r'<a[^>]+href="([^"]+)"[^>]*>'
            r'(.*?)'
            r'</a>\s*'
            r'</h2>',

            html,

            re.DOTALL | re.IGNORECASE

        )


        for match in result_matches:

            tracking_url = unescape(
                match.group(1)
            )

            title_html = match.group(2)


            title = clean_text(
                title_html
            )


            if not title:

                continue


            # --------------------------------------------
            # Decode the actual URL
            # --------------------------------------------

            url = decode_bing_url(
                tracking_url
            )


            if not url.startswith("http"):

                continue


            parsed = urlparse(
                url
            )


            # Ignore Bing internal pages

            if (
                "bing.com"
                in parsed.netloc.lower()
            ):

                continue


            # --------------------------------------------
            # Find snippet after this result
            # --------------------------------------------

            search_start = match.end()


            nearby_html = html[
                search_start:
                search_start + 5000
            ]


            snippet_match = re.search(

                r'<div[^>]*class="[^"]*b_caption[^"]*"'
                r'[^>]*>.*?'
                r'<p[^>]*>(.*?)</p>',

                nearby_html,

                re.DOTALL | re.IGNORECASE

            )


            snippet = ""


            if snippet_match:

                snippet = clean_text(
                    snippet_match.group(1)
                )


            # --------------------------------------------
            # Avoid duplicate URLs
            # --------------------------------------------

            duplicate = False


            for existing in results:

                if existing["url"] == url:

                    duplicate = True

                    break


            if duplicate:

                continue


            results.append({

                "title":
                    title,

                "url":
                    url,

                "snippet":
                    snippet

            })


            if len(results) >= max_results:

                break


        print(
            f"Bing results found: {len(results)}"
        )


        return results


    except Exception as e:

        print(
            "\nBing search error:",
            e
        )

        return []