import assert from "node:assert/strict";
import test from "node:test";
import { describeSteps } from "../src/chat/steps.ts";

test("describes each step in plain words", () => {
  const steps = ["Analysing the question...", "Planning...", "Looking for items: usb 3.0 hub. Looking for items: cable.", "Planning...", "Fetching user reviews...", "Planning..."];
  assert.deepEqual(describeSteps(steps), [
    "Reading your question",
    "Working out what to look for",
    "Searching for “usb 3.0 hub”",
    "Searching for “cable”",
    "Comparing what I found",
    "Reading customer reviews",
    "Comparing what I found",
  ]);
  assert.deepEqual(describeSteps([]), []);
});
