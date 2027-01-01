/** Turns the API's progress messages into what a visitor sees. The last one is the current step. */
export function describeSteps(steps: string[]): string[] {
  const seen: string[] = [];
  let searched = false;
  for (const step of steps) {
    const searches = [...step.matchAll(/Looking for items: (.+?)\.(?= Looking for items:| Fetching|$)/g)];
    for (const [, query] of searches) seen.push(`Searching for “${query}”`);
    if (step.includes("Fetching user reviews")) seen.push("Reading customer reviews");
    searched ||= searches.length > 0;
    if (step.startsWith("Analysing")) seen.push("Reading your question");
    if (step.startsWith("Planning")) seen.push(searched ? "Comparing what I found" : "Working out what to look for");
  }
  return seen.filter((text, i) => text !== seen[i - 1]);
}
