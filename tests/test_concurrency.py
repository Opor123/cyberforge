"""The Today page fires several API calls at once; they must not trip over each other."""
from concurrent.futures import ThreadPoolExecutor

PATHS = ["/api/recommendations?limit=6", "/api/progress", "/api/reviews",
         "/api/activity?limit=8", "/api/profile", "/api/health"]


def test_parallel_requests_do_not_corrupt_each_other(client):
    with ThreadPoolExecutor(max_workers=12) as pool:
        codes = list(pool.map(lambda p: client.get(p).status_code, PATHS * 40))
    assert codes == [200] * len(codes)
