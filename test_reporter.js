import { htmlReport } from "https://raw.githubusercontent.com/benc-uk/k6-reporter/2.4.0/dist/bundle.js";
export default function() {}
export function handleSummary(data) {
  return { "summary.html": htmlReport(data) };
}
