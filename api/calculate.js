export default function handler(req, res) {
    // 프론트엔드에서 보낸 URL 쿼리 파라미터(a, b) 추출
    const { a, b } = req.query;

    // 파라미터가 없거나 숫자가 아닌 경우의 예외 처리
    if (!a || !b || isNaN(a) || isNaN(b)) {
        return res.status(400).json({ error: "유효한 숫자를 입력해주세요." });
    }

    // 숫자로 변환하여 더하기 연산 수행
    const sum = Number(a) + Number(b);

    // 결과를 JSON 형태로 200 상태 코드와 함께 반환
    res.status(200).json({ result: sum });
}