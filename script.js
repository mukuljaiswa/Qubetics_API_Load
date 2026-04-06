import http from 'k6/http';
import { check, sleep } from 'k6';
import { htmlReport } from 'https://raw.githubusercontent.com/benc-uk/k6-reporter/2.4.0/dist/bundle.js';

// Read configuration from environment variables, or use sensible defaults.
// These variables will be passed by the Flask backend GUI.
export let options = {
    vus: __ENV.VUS ? parseInt(__ENV.VUS) : 10,
    duration: __ENV.DURATION ? __ENV.DURATION : '30s',
};

const BASE_URL = __ENV.BASE_URL || 'https://evm-backend.qubetics.work';

export default function () {
    // 1. Explorer & Graphs (7)
    let res1 = http.get(`${BASE_URL}/qubetics/explorer/current-token-price`);
    check(res1, { 'current-token-price status is 200': (r) => r.status === 200 });

    let res2 = http.get(`${BASE_URL}/qubetics/explorer/graph/tps?interval=30&time=daily`);
    check(res2, { 'graph tps status is 200': (r) => r.status === 200 });

    let res3 = http.get(`${BASE_URL}/qubetics/explorer/graph/coin-price`);
    check(res3, { 'graph coin-price status is 200': (r) => r.status === 200 });

    let res4 = http.get(`${BASE_URL}/qubetics/explorer/graph/account`);
    check(res4, { 'graph account status is 200': (r) => r.status === 200 });

    let res5 = http.get(`${BASE_URL}/qubetics/explorer/graph/coin-transfer`);
    check(res5, { 'graph coin-transfer status is 200': (r) => r.status === 200 });

    let res6 = http.get(`${BASE_URL}/qubetics/explorer/graph/tx-fee`);
    check(res6, { 'graph tx-fee status is 200': (r) => r.status === 200 });

    let res7 = http.get(`${BASE_URL}/qubetics/explorer/dashboard`);
    check(res7, { 'dashboard status is 200': (r) => r.status === 200 });

    // 2. Transactions (1)
    let res8 = http.get(`${BASE_URL}/qubetics/transactions/get-all-transactions`);
    check(res8, { 'get-all-transactions status is 200': (r) => r.status === 200 });

    // 3. Blocks (2)
    let res9 = http.get(`${BASE_URL}/qubetics/blocks/get-all-blocks`);
    check(res9, { 'get-all-blocks status is 200': (r) => r.status === 200 });

    let res10 = http.get(`${BASE_URL}/qubetics/blocks/state-sync`);
    check(res10, { 'state-sync status is 200': (r) => r.status === 200 });

    // 4. Tokens (1)
    let res11 = http.get(`${BASE_URL}/qubetics/tokens/all-tokens`);
    check(res11, { 'all-tokens status is 200': (r) => r.status === 200 });

    // 5. Validators (1)
    let res12 = http.get(`${BASE_URL}/qubetics/validators/getAllValidators`);
    check(res12, { 'getAllValidators status is 200': (r) => r.status === 200 });

    // Contracts (1)
    let res13 = http.get(`${BASE_URL}/qubetics/contracts/all-contracts`);
    check(res13, { 'all-contracts status is 200': (r) => r.status === 200 });

    // Random sleep between 1-3 seconds to simulate think time and prevent completely overloading the endpoints immediately
    sleep(Math.random() * 2 + 1);
}

export function handleSummary(data) {
    // Generate beautiful HTML from the k6-reporter module
    return {
        "summary.html": htmlReport(data, { title: 'Qubetics API Load Test Report' }),
        "summary.json": JSON.stringify(data)
    };
}
