-- Tomorrow's schedule by technician
SELECT t.name AS technician, s.slot, c.name AS customer, s.status, s.reason
FROM schedule s
JOIN technicians t ON t.id = s.technician_id
JOIN visits v ON v.id = s.visit_id
JOIN customers c ON c.id = v.customer_id
WHERE s.visit_date = CURRENT_DATE + 1
ORDER BY t.name, array_position(ARRAY['9-11', '11-1', '2-4', '4-6'], s.slot);
