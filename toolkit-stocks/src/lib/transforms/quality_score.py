from domain.financial_quality_score.quality_score import calculate_quality_score
from lib.module.printf import level as lv, log_tb
from lib.transforms.common import require_stock_id, ttm_anchor, analysis_envelope


def build_quality_score(stock_id: int) -> dict:
	try:
		require_stock_id(stock_id)

		fiscal_date, period = ttm_anchor(stock_id)

		quality_score = calculate_quality_score(stock_id, fiscal_date, period)

		return analysis_envelope(stock_id, fiscal_date, period, {
			"quality_score": quality_score["quality_score"],
			"median_comparison": quality_score["median_comparison"],
		})
	except Exception as err:
		log_tb(err, lv.ERROR)
		return {}
