# AI and crawler discoverability

This repository is public. Its discoverability can be improved with clear metadata and a concise index of the most useful project files. These changes help a crawler or coding agent that can access the repository, but they cannot guarantee that any particular search engine or AI service will crawl, index, or cite it.

## What this repository provides

- A focused root-level [`llms.txt`](../llms.txt) that summarizes the project, links to its main documentation, and states important scope limits.
- A README that describes the stack, cloud providers, features, setup steps, API, and custom license.
- GitHub topics and a repository description using specific terms such as multi-cloud management, AWS, Azure, Google Cloud, FastAPI, React, and SAML SSO.
- Markdown guides with direct navigation to setup, architecture, features, and release information.

The `llms.txt` format is a community proposal for a concise, agent-readable index. It is a useful best-effort navigation file, not a guarantee of adoption or indexing. See the [llms.txt proposal](https://llmstxt.org/).

## GitHub controls crawling of github.com

A repository owner cannot change GitHub's platform-level `robots.txt` by adding a `robots.txt` file to the repository. GitHub publishes its own crawler rules at [`github.com/robots.txt`](https://github.com/robots.txt), including rules for named AI crawlers and paths on GitHub. Respect those rules; do not attempt to bypass a disallow rule.

For bots and tools that use GitHub's supported interfaces, public repository content can also be obtained through the [GitHub REST API](https://docs.github.com/en/rest/repos/contents) and other documented APIs, subject to their authentication requirements and rate limits. The repository cannot grant an external AI provider special crawling rights or compel it to include the project in model training or search results.

## What to do next

1. Keep the repository public and keep the description, topics, README, and `llms.txt` accurate as features change.
2. Link to the relevant documentation from the README and release notes rather than relying on a single index file.
3. Publish tagged releases and release notes when a version is ready, so crawlers and people can distinguish released behavior from work in progress.
4. If a particular service cannot access a GitHub URL because of GitHub's crawler policy, use its documented GitHub integration or API support. For a crawl-access request affecting GitHub itself, follow the contact path in GitHub's `robots.txt`.
5. Do not remove or obscure the custom license to increase discovery. The repository is public and source-available, but its license is not an open-source license; see [`LICENSE`](../LICENSE).


For practical search-engine queries and AI-assisted repository reading, see [Search and AI access](SEARCH_AND_AI_ACCESS.md).