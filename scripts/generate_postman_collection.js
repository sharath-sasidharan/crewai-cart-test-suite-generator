import fs from 'fs';
import path from 'path';

const INPUT_PATH = path.resolve('output', 'test_cases.json');
const OUTPUT_PATH = path.resolve('output', 'test_cases.postman_collection.json');
const ROUTES_CONFIG = path.resolve('postman_routes.config.json');

function loadTestCases(filePath) {
	const raw = fs.readFileSync(filePath, 'utf8');
	const data = JSON.parse(raw);
	if (!Array.isArray(data)) {
		throw new Error('test_cases.json must be an array');
	}
	return data;
}

function inferRouteFromTitle(title) {
	const t = (title || '').toLowerCase();
	if (t.includes('remove')) return { method: 'DELETE', path: ['cart', 'item'] };
	if (t.includes('update') || t.includes('change')) return { method: 'PATCH', path: ['cart', 'item'] };
	if (t.includes('display total') || t.includes('view total') || t.includes('total price')) return { method: 'GET', path: ['cart', 'total'] };
	if (t.includes('add')) return { method: 'POST', path: ['cart', 'item'] };
	return { method: 'POST', path: ['cart'] };
}

function applyRoutesConfig(routeConfig, title, fallback) {
	if (!routeConfig) return fallback;
	const exact = routeConfig.exact?.[title];
	if (exact) return { method: exact.method || fallback.method, path: exact.path || fallback.path };
	for (const rule of routeConfig.contains || []) {
		if (title.toLowerCase().includes((rule.match || '').toLowerCase())) {
			return { method: rule.method || fallback.method, path: rule.path || fallback.path };
		}
	}
	return fallback;
}

function testCaseToRequestItem(testCase, index, routeConfig) {
	const name = testCase.title || `Test Case ${index + 1}`;
	const scenarioType = testCase.scenario_type || 'scenario';
	const expected = testCase.expected_result || '';
	const steps = Array.isArray(testCase.steps) ? testCase.steps.join(' -> ') : '';
	const data = testCase.data || {};

	const inferred = inferRouteFromTitle(name);
	const route = applyRoutesConfig(routeConfig, name, inferred);

	const url = {
		raw: `{{baseUrl}}/${route.path.join('/')}`,
		host: ['{{baseUrl}}'],
		path: route.path
	};

	const headers = [
		{ key: 'Content-Type', value: 'application/json' }
	];
	if (process.env.ADD_AUTH_HEADER !== 'false') {
		headers.push({ key: 'Authorization', value: 'Bearer {{authToken}}' });
	}

	const request = {
		method: route.method,
		header: headers,
		url,
		body: route.method === 'GET' || route.method === 'DELETE' ? undefined : {
			mode: 'raw',
			raw: JSON.stringify(data, null, 2)
		},
		description: `${scenarioType.toUpperCase()} | Steps: ${steps}\nExpected: ${expected}`
	};

	const tests = [];
	// Basic status check based on scenario type
	if ((scenarioType || '').toLowerCase() === 'negative') {
		tests.push("pm.test('expects client error or validation failure', function () { pm.expect(pm.response.code).to.be.within(400, 499); });");
	} else {
		tests.push("pm.test('status is success', function () { pm.expect(pm.response.code).to.be.within(200, 299); });");
	}
	// If expected text provided, assert it appears in body
	if (expected) {
		tests.push("pm.test('expected text present', function () { pm.expect(pm.response.text()).to.include('" + expected.replace(/"/g, "\\\"") + "'); });");
	}

	return {
		name,
		request,
		response: [],
		event: [
			{ listen: 'test', script: { exec: tests, type: 'text/javascript' } }
		]
	};
}

function groupByScenario(testCases) {
	const groups = {};
	testCases.forEach(tc => {
		const key = (tc.scenario_type || 'scenario').toLowerCase();
		(groups[key] = groups[key] || []).push(tc);
	});
	return groups;
}

function buildCollection(testCases, routeConfig) {
	const grouped = groupByScenario(testCases);
	const items = Object.keys(grouped).sort().map(groupName => ({
		name: groupName.toUpperCase(),
		item: grouped[groupName].map((tc, i) => testCaseToRequestItem(tc, i, routeConfig))
	}));
	return {
		info: {
			name: 'E-commerce Test Cases (Generated)',
			schema: 'https://schema.getpostman.com/json/collection/v2.1.0/collection.json',
			_description: 'Generated from output/test_cases.json'
		},
		item: items,
		variable: [
			{ key: 'baseUrl', value: 'http://localhost:8000' },
			{ key: 'authToken', value: '' }
		]
	};
}

function main() {
	if (!fs.existsSync(INPUT_PATH)) {
		console.error(`Input not found: ${INPUT_PATH}`);
		process.exit(1);
	}
	const cases = loadTestCases(INPUT_PATH);
	let routeConfig = undefined;
	if (fs.existsSync(ROUTES_CONFIG)) {
		try {
			routeConfig = JSON.parse(fs.readFileSync(ROUTES_CONFIG, 'utf8'));
		} catch (e) {
			console.warn('Failed to read postman_routes.config.json, using defaults');
		}
	}
	const collection = buildCollection(cases, routeConfig);
	fs.writeFileSync(OUTPUT_PATH, JSON.stringify(collection, null, 2), 'utf8');
	console.log(`Postman collection written to ${OUTPUT_PATH}`);
}

main();


