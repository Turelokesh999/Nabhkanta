// The two calculators, with easy round numbers to start from.
NK.start(async () => {
  NK.use("fit-calculator", NK.$("fit"), { tonnes: 100000, acres: 10, height: 5 });
  NK.use("truck-calculator", NK.$("truck"), { tonnes: 2000, truck: 10 });
});
