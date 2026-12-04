// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

// https://astro.build/config
export default defineConfig({
	// Served from the root of the Cloudflare Pages domain, so no `base`.
	site: 'https://eero-api-docs.pages.dev',
	integrations: [
		starlight({
			title: 'eero-api',
			description:
				'Async Python SDK for Eero mesh Wi-Fi networks: authentication, raw JSON responses, caching and a full reference of the public API.',
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/fulviofreitas/eero-api' },
			],
			editLink: {
				baseUrl: 'https://github.com/fulviofreitas/eero-api/edit/master/docs/',
			},
			// Pagefind full-text search is built into Starlight; stated explicitly.
			pagefind: true,
			lastUpdated: false,
			customCss: ['./src/styles/custom.css'],
			sidebar: [
				{
					label: 'Getting Started',
					items: [
						{ label: 'Introduction', slug: 'getting-started/introduction' },
						{ label: 'Quick start', slug: 'getting-started/quick-start' },
					],
				},
				{
					label: 'Installation',
					items: [{ label: 'Installing eero-api', slug: 'installation' }],
				},
				{
					label: 'Configuration',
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
						{ label: 'Network targeting and caching', slug: 'guides/targeting-and-caching' },
						{ label: 'Error handling', slug: 'guides/error-handling' },
						{ label: 'Low-level EeroAPI', slug: 'guides/low-level-api' },
						{ label: 'Logging and redaction', slug: 'guides/logging-and-redaction' },
					],
				},
				{
					label: 'API Reference',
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
						{ label: 'Exceptions', slug: 'reference/exceptions' },
						{ label: 'Error catalogue', slug: 'reference/errors' },
						{ label: 'Utilities', slug: 'reference/utilities' },
					],
				},
				{
					label: 'FAQ & Troubleshooting',
					items: [
						{ label: 'FAQ', slug: 'faq' },
						{ label: 'Troubleshooting', slug: 'troubleshooting' },
					],
				},
			],
		}),
	],
});
