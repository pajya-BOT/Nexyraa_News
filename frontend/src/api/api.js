const BASE_URL = "http://127.0.0.1:8000";

export const getSectorMood = async () => {
  const res = await fetch(`${BASE_URL}/sector-mood`);
  return res.json();
};
