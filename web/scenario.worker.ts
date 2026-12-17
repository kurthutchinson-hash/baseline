import { run } from "./sim";
let base: number[] | undefined;
self.onmessage = ({ data: { input, team, delta, home } }) => {
  base ??= run(input, team, 0, 0);
  const scenario =
    delta === 0 && home === 0 ? base : run(input, team, delta, home);
  if (![...base, ...scenario].every(Number.isFinite))
    throw Error("Invalid forecast");
  self.postMessage({ base, scenario });
};
