export async function fetchRankedBorrowers() {
  const res = await fetch("/api/risk/ranked");
  if (!res.ok) throw new Error(`Request failed: ${res.status}`);
  return res.json();
}
