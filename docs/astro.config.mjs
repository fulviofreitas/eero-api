// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import starlightLlmsTxt from 'starlight-llms-txt';

// https://astro.build/config
export default defineConfig({
	// Served from the root of the Cloudflare Pages domain, so no `base`.
	site: 'https://eero-api-docs.pages.dev',
	integrations: [
		starlight({
			title: 'eero-api',
			description:
				'Async Python SDK for Eero mesh Wi-Fi networks: authentication, raw JSON responses, caching, and a complete reference of the public API.',
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/fulviofreitas/eero-api' },
			],
			editLink: {
				baseUrl: 'https://github.com/fulviofreitas/eero-api/edit/master/docs/',
			},
			// Pagefind full-text search is built into Starlight; stated explicitly.
			pagefind: true,
			lastUpdated: false,
			logo: { src: './src/assets/logo.svg', alt: '', replacesTitle: false },
			favicon: '/favicon.svg',
			titleDelimiter: '·',
			head: [{ tag: 'meta', attrs: { name: 'theme-color', content: '#0a0d12' } }],
			customCss: ['./src/styles/theme.css', './src/styles/site.css', './src/styles/reference.css'],
			components: {
				Hero: './src/components/Hero.astro',
				MarkdownContent: './src/components/MarkdownContent.astro',
			},
			expressiveCode: {
				themes: ['github-dark-default', 'github-light-default'],
				styleOverrides: {
					borderRadius: '0.65rem',
					borderColor: 'var(--ea-border-strong)',
					codeFontFamily: "'JetBrains Mono Variable', ui-monospace, SFMono-Regular, Menlo, monospace",
					codeFontSize: '0.8125rem',
					codeLineHeight: '1.7',
					uiFontFamily: "'Inter Variable', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
					codePaddingBlock: '0.9rem',
					codePaddingInline: '1.1rem',
					frames: {
						shadowColor: 'transparent',
						editorActiveTabIndicatorTopColor: 'transparent',
						editorActiveTabIndicatorBottomColor: 'var(--sl-color-accent)',
					},
				},
			},
			plugins: [
				// Machine-readable docs for AI agents: /llms.txt, /llms-full.txt, /llms-small.txt
				// and one file per custom set under /_llms-txt/.
				starlightLlmsTxt({
					projectName: 'eero-api',
					description:
						'eero-api is an unofficial async Python 3.12+ SDK for the Eero mesh Wi-Fi cloud API. Use EeroClient (cached, resolves a preferred network) or EeroAPI (low-level, one attribute per API domain). Every method returns the raw JSON envelope {"meta": ..., "data": ...}.',
					details:
						'- Install with `pip install eero-api`; import from `eero`.\n- The SDK is async only: use `async with EeroClient() as client:` and `await` every method.\n- Some writes restart every eero in the mesh (DNS, DHCP, some security settings). Read the network settings guide before automating writes.',
					customSets: [
						{
							label: 'Guides',
							description: 'Task-oriented guides with runnable examples.',
							paths: ['getting-started/**', 'installation', 'configuration/**', 'guides/**'],
						},
						{
							label: 'API reference',
							description: 'Every public class, method, exception, and helper, with exact signatures.',
							paths: ['reference/**'],
						},
					],
					promote: ['index*', 'getting-started/**', 'installation'],
					demote: ['project/**'],
				}),
			],
			sidebar: [
				{
					label: 'Start here',
					items: [
						{ label: 'Introduction', slug: 'getting-started/introduction' },
						{ label: 'Installation', slug: 'installation' },
						{ label: 'Quick start', slug: 'getting-started/quick-start' },
					],
				},
				{
					label: 'Configure',
					items: [
						{ label: 'Authentication', slug: 'configuration/authentication' },
						{ label: 'Session persistence', slug: 'configuration/session-persistence' },
						{ label: 'Client options', slug: 'configuration/client-options' },
					],
				},
				{
					label: 'Guides',
					items: [
						{ label: 'Networks', slug: 'guides/networks' },
						{ label: 'Devices', slug: 'guides/devices' },
						{ label: 'Eero nodes', slug: 'guides/eeros' },
						{ label: 'Profiles and schedules', slug: 'guides/profiles-and-schedules' },
						{ label: 'Network settings', slug: 'guides/network-settings' },
						{ label: 'Targeting and caching', slug: 'guides/targeting-and-caching' },
						{ label: 'Error handling', slug: 'guides/error-handling' },
						{ label: 'Low-level EeroAPI', slug: 'guides/low-level-api' },
						{ label: 'Logging and redaction', slug: 'guides/logging-and-redaction' },
						{ label: 'Recipes', slug: 'guides/recipes' },
					],
				},
				{
					label: 'Reference',
					items: [
						{ label: 'Overview', slug: 'reference/overview' },
						{ label: 'EeroClient', slug: 'reference/eero-client' },
						{
							label: 'EeroClient methods',
							collapsed: true,
							items: [{ autogenerate: { directory: 'reference/client' } }],
						},
						{ label: 'EeroAPI', slug: 'reference/eero-api' },
						{
							label: 'Domain APIs',
							collapsed: true,
							items: [{ autogenerate: { directory: 'reference/domains' } }],
						},
						{ label: 'Raw response format', slug: 'reference/raw-responses' },
						{ label: 'Exceptions', slug: 'reference/exceptions' },
						{ label: 'Error catalog', slug: 'reference/errors' },
						{ label: 'Utilities', slug: 'reference/utilities' },
					],
				},
				{
					label: 'Help',
					collapsed: true,
					items: [
						{ label: 'FAQ', slug: 'faq' },
						{ label: 'Troubleshooting', slug: 'troubleshooting' },
					],
				},
				{
					label: 'Project',
					collapsed: true,
					items: [
						{ label: 'Migration guide', slug: 'project/migration' },
						{ label: 'Deprecations', slug: 'project/deprecations' },
						{ label: 'Contributing', slug: 'project/contributing' },
						{ label: 'Use with AI agents', slug: 'project/ai-agents' },
						{
							label: 'Changelog',
							link: 'https://github.com/fulviofreitas/eero-api/blob/master/CHANGELOG.md',
							attrs: { target: '_blank', rel: 'noopener' },
						},
					],
				},
			],
		}),
	],
});
