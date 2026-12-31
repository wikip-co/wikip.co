export const state = ({stage}) => ({
  "start": "Read event",
  "no": "No release",
  "yes": "Collect sources",
  "work": "Generate pages",
  "check": "Check build success",
  "done": "Publish site output",
  "failed": "Check unsuccessful"
})[stage];
export const group = ({stage}) => stage === "done" ? "Complete" :
  ["no","failed"].includes(stage) ? "Other path" : "In progress";
export const colors = {"In progress":"blue","Other path":"orange",Complete:"teal"};
export const step = (action, from, to) => ({
  PrepareError: "Cannot stage posts",
  Gate: to.sourcesAvailable ? "sourcesAvailable" : "otherwise",
  Work: "proceed", Check: "check result",
  Finish: to.checked ? "pass" : "fail", Stop: "end",
})[action];
