<!--
{
  "date": "2026-12-23",
  "image": "search-console-ai-performance-report",
  "imageAlt": "Search Console AI performance report: clicks, impressions and CTR from AI Overviews and AI Mode, with AI query groups and an impression share range.",
  "seoTitle": "Search Console AI Report: Clicks, CTR and Query Groups",
  "section": "Google Updates",
  "tags": ["Search Console", "AI Overviews", "AI Mode"],
  "keywords": ["search console ai performance report", "generative ai performance report search console", "search console ai overviews report", "ai mode clicks search console", "ai query groups search console", "impression share search console", "googsrc=ai-uk", "track ai overview traffic"],
  "takeaways": [
    "Search Console's generative AI performance report shows clicks, impressions and CTR from AI Overviews and AI Mode, and Google added clicks and CTR on 1 December 2026.",
    "AI query groups replace single queries, because Google says AI searches are too unique to list one by one, and impression share shows the percentage of AI answers in a group that linked to the site.",
    "The AI report's data is part of the Web search type in the main Performance report, so AI clicks are already inside the total and should not be added to it again.",
    "Google's 3 tips for the report are to study pages with a high CTR, check which pages earn traffic consistently, and check impression share for topics that matter to the business."
  ],
  "about": [
    {"name": "Google Search Console", "sameAs": "https://www.wikidata.org/wiki/Q328216"},
    {"name": "Generative AI performance report"},
    {"name": "AI Overviews"}
  ],
  "mentions": [
    {"name": "AI Mode"},
    {"name": "Google Discover"},
    {"name": "Google Analytics"},
    {"name": "Search Console API"},
    {"name": "YouTube", "sameAs": "https://www.wikidata.org/wiki/Q866"},
    {"name": "Instagram"},
    {"name": "TikTok"},
    {"name": "HTTP referer"}
  ],
  "citations": [
    "https://developers.google.com/search/blog/2026/12/search-generative-ai-insights",
    "https://support.google.com/webmasters/answer/16984139",
    "https://developers.google.com/search/docs/fundamentals/ai-optimization-guide",
    "https://developers.google.com/search/blog/2026/12/search-console-api-ai-platforms",
    "https://developers.google.com/webmaster-tools/v1/searchanalytics/query",
    "https://developers.google.com/search/docs/monitor-debug/identify-google-search-traffic",
    "https://support.google.com/analytics/answer/19061024"
  ]
}
-->
# Search Console AI Performance Report: Clicks, CTR and AI Query Groups

Meta Title: Search Console AI Report: Clicks, CTR and Query Groups
Meta Description: Search Console's AI performance report shows clicks, impressions and CTR from AI Overviews and AI Mode, plus AI query groups with impression share ranges.

[[answer]]
The Search Console AI performance report shows how often a site appears in Google's generative AI features, such as AI Overviews and AI Mode, and how many clicks those appearances earn. Google added clicks and click-through rate (CTR) to the report on 1 December 2026, next to the impressions it already showed.

The same update added AI query groups with an impression share range, AI reporting for YouTube, Instagram, TikTok and X accounts, and property groups that combine a website with its social channels. Query groups replace single queries because Google says AI searches are too unique to list one by one.

The AI report's data is part of the Web search type in the main Performance report. AI clicks are therefore already inside a site's total clicks, and a report that adds them again counts them twice.

[[toc]]

## What Is the AI Performance Report in Search Console?

The AI performance report in Search Console is a report that shows clicks and impressions from Google's generative AI features on Search, which are AI Overviews and AI Mode. Google's Search Console Help calls it the generative AI performance report, and Google keeps a second version of the report for its feed of articles and videos in the Google app.

The report has limits that Google lists. It includes no data from Search Labs experiments, the Gemini app or other Google products outside Search, and it shows no average position and no single queries.

A site that does not see the report usually has too few impressions in generative AI features, according to Google. The report can also be missing when the property is excluded from Search generative AI features in Search Console, which is a setting the site owner controls.

## What Changed on 1 December 2026?

Google announced 4 Search Console updates on 1 December 2026 in a post on the Search Central Blog, and 2 of them changed the AI performance report directly. The table lists each update and what it shows.

| Update | What it shows | Who sees it |
| --- | --- | --- |
| Clicks and CTR | Clicks and average CTR next to impressions, in both generative AI reports | Every property with AI impressions |
| AI query groups and impression share | Groups of similar queries that led to AI answers, with an impression share range for each group | A global subset of properties first, then wider |
| AI reporting for platform properties | The same AI reports for YouTube, Instagram, TikTok and X content | Owners of verified platform properties |
| Property groups | One overview of a website and its related social and video channels | Accounts with related web and platform properties |

Google followed the report update with an API change on 9 December 2026. The Search Console API now returns clicks, impressions and CTR from generative AI features when a request sets the scope to `generativeAi`, with data back to 18 May 2026.

## How to Read AI Clicks, Impressions and CTR

AI clicks, impressions and CTR in the AI performance report work like the same metrics in the main Performance report, but they count only appearances in AI Overviews and AI Mode. An impression means an AI answer showed a link to the site, a click means a person followed that link, and CTR is clicks divided by impressions.

[[video:09]]

The gap between impressions and clicks tells 2 different stories. A page with many AI impressions and few clicks is cited but not visited, while a page with a high CTR earns visits from the same kind of answer.

1. Toggle the 3 metrics: Turn on total clicks, total impressions and average CTR above the chart.
2. Open the Pages table: Sort by impressions, then compare the CTR of the top pages.
3. Slice by country and device: Google states that the AI report supports the same dimensions, such as country and device, as the main report.

## What Are AI Query Groups and Impression Share?

AI query groups are sets of semantically similar searches that led to a site appearing in AI Overviews or AI Mode, shown in the Search Console Insights report rather than in the AI performance report. Google states that it groups them because so many AI searches are one-of-a-kind that it cannot show single queries while meeting its privacy standards.

Each query group carries 2 metrics in the new Generative AI features card. Impressions count the site's appearances across the group, and impression share is the percentage of AI answers for the group that included at least one link to the site.

| Impression share range | What it means |
| --- | --- |
| 0 to 20% | Fewer than 1 in 5 AI answers for the group linked to the site |
| 20 to 40% | Between 1 in 5 and 2 in 5 AI answers linked to the site |
| 40 to 60% | Between 2 in 5 and 3 in 5 AI answers linked to the site |
| 60 to 80% | Between 3 in 5 and 4 in 5 AI answers linked to the site |
| 80 to 100% | At least 4 in 5 AI answers for the group linked to the site |

Google shows impression share only for query groups with more than 100 impressions. The card is rolling out gradually to a global subset of properties first, so many sites do not see it yet.

## AI Report vs Performance Report: What Each One Counts

The AI report and the main Performance report overlap, and the AI report is a slice of the main one. Google's Search Console Help states that the generative AI performance report includes data from the Web search type in the Performance report.

[[video:18]]

The overlap changes how a site builds an AI traffic report. The 3 rules below follow Google's Search Console Help and its API reference.

1. Subtract, do not add: The API's default "overall" scope already includes results from generative AI features, so overall minus AI gives the other Search results.
2. Read no rows as zero: Google states that the API returns no rows for a period with no generative AI impressions, so an empty response is not a broken connection.
3. Wait for a full year to compare years: The AI data starts on 18 May 2026, so a year-over-year view of AI traffic becomes possible from May 2027.

## How to Track AI Search Traffic in Your Analytics

A site tracks AI search traffic outside the AI performance report with 3 sources: the HTTP Referer header, the `googsrc=ai-uk` URL parameter and the Generative AI report in Google Analytics. Each source shows a different part of the same visits.

[[video:20]]

1. The Referer header: Google's documentation explains how to identify Google Search visits in analytics and server logs from the Referer header, which does not include the search query.
2. The UK parameter: When users in the United Kingdom click a link in Search generative AI features, such as AI Overviews and AI Mode, Google adds `googsrc=ai-uk` to the URL, and only for organic links, not Google Ads.
3. The Google Analytics report: The Generative AI report in Google Analytics shows impressions, clicks and CTR by page after Search Console is linked, and Google states that these metrics are not combined with sessions, users or key events.

A click in Search Console and a session in Google Analytics are different units, so the 2 numbers do not match. Google's traffic documentation also explains why analytics numbers differ from Search Console.

## How to Use the Report: Google's 3 Tips

Google gives 3 tips for the AI performance report in its guide to optimizing for generative AI features. Each tip turns the report into a content decision.

1. Study pages with a high CTR: Google advises looking at the content and context of pages with a relatively high CTR, such as how they answer related questions, to find lessons for other pages.
2. Check which pages earn traffic consistently: Compare a recent period with a previous one, and separate pages that keep earning impressions and clicks from pages that spike and then fade, such as news or seasonal content.
3. Check impression share for core topics: When impression share is low for a topic that matters to the business, Google suggests reviewing the content to make sure it is up to date, or creating content that meets users' needs.

Trending query groups add a fourth signal. Google states that trending-up groups can give ideas on what to create next, because they may reflect the audience's growing interests.

## What My Case Studies Show About AI Citations

My case study work points to the same link between rankings and AI citations that Google describes. Google states that its generative AI features are rooted in its core Search ranking and quality systems, and the turbocharger collection page showed that pattern in live checks.

[[proof:From my case study|Position 20 to #1, cited in AI Overviews|A US diesel parts store's turbocharger collection page moved from around position 20 to #1 for 3 US searches after a semantic rewrite, and the 3 searches where it ranked #1 were the same 3 where the AI Overview cited it.|3~searches at #1;3~AI Overview citations;18 Nov~live check date|/case-studies/diesel-turbocharger-collection-page/|Read the turbocharger case study]]

Those results come from live checks on 18 November 2026, before Google added clicks and CTR to the AI report. The AI performance report now measures the same kind of citation inside Search Console, with impression share for the query groups behind it.

[[cta:services]]

## References

Google documentation and statements:

1. Google Search Central Blog, [Deeper insights into your Search generative AI and property group performance in Search Console](https://developers.google.com/search/blog/2026/12/search-generative-ai-insights), 1 December 2026
2. Search Console Help, [Generative AI performance report (Search)](https://support.google.com/webmasters/answer/16984139)
3. Google Search Central, [Optimizing your website for generative AI features on Google Search](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide), updated 2 December 2026
4. Google Search Central Blog, [Generative AI performance data and platform properties in the Search Console API](https://developers.google.com/search/blog/2026/12/search-console-api-ai-platforms), 9 December 2026
5. Google for Developers, [Search Analytics: query](https://developers.google.com/webmaster-tools/v1/searchanalytics/query), Search Console API reference
6. Google Search Central, [Identify Google Search traffic in your web analytics](https://developers.google.com/search/docs/monitor-debug/identify-google-search-traffic), updated 1 December 2026
7. Google Analytics Help, [Generative AI report](https://support.google.com/analytics/answer/19061024)
