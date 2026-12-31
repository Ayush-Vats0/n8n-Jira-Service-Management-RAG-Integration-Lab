WEBHOOK_URL='http://localhost:5678/webhook-test/incident-intake'

OUT="test-results/phase-1/INC-07_service_outage_classification_and_escalation"

mkdir -p "$OUT"

{
    echo "Test ID: INC-07"
    echo "Scenario: Service Outage Classification And Escalation"
    echo "Timestamp: $(date -Is)"
    echo "Payload: P4-INC-07-001"
    echo

    curl -sS \
        -X POST \
        -H "Content-Type: application/json" \
        --data-binary @test-payloads/phase-1/INC-07_service_outage_classification_and_escalation/INC-07-001.json \
        -D "$OUT/response-headers.txt" \
        -o "$OUT/response-body.json" \
        -w "HTTP Status: %{http_code}\n" \
        "$WEBHOOK_URL"

    CURL_EXIT=$?

    echo "Curl Exit Code: $CURL_EXIT"
    echo
    echo "Response Headers:"
    cat "$OUT/response-headers.txt"
    echo
    echo "Response Body:"
    cat "$OUT/response-body.json"
    echo

} 2>&1 | tee "$OUT/response.log"
