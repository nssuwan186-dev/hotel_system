-- enterprise_id_control.sql
-- สร้างระบบทะเบียนรหัสกลาง (Master ID Registry) เพื่อการตรวจสอบและควบคุม

DROP VIEW IF EXISTS view_id_control_center;

CREATE VIEW view_id_control_center AS
-- ส่วนของลูกค้า
SELECT 
    'CUSTOMER' as entity_type,
    id as internal_id,
    'CUST-' || printf('%05d', id) as public_id_tag,
    name as reference_name,
    'Linked to: ' || (SELECT COUNT(*) FROM bookings WHERE customer_id = customers.id) || ' Bookings' as status_summary
FROM customers

UNION ALL

-- ส่วนของบริษัท
SELECT 
    'COMPANY' as entity_type,
    id as internal_id,
    'CORP-' || printf('%05d', id) as public_id_tag,
    company_name as reference_name,
    'Tax ID: ' || tax_id as status_summary
FROM companies

UNION ALL

-- ส่วนของพนักงาน
SELECT 
    'STAFF' as entity_type,
    id as internal_id,
    'STAFF-' || printf('%05d', id) as public_id_tag,
    name as reference_name,
    'Position: ' || position as status_summary
FROM staff

UNION ALL

-- ส่วนของห้องพัก
SELECT 
    'ROOM' as entity_type,
    id as internal_id,
    'ROOM-' || printf('%05d', id) as public_id_tag,
    'Room No: ' || room_number as reference_name,
    'Status: ' || status as status_summary
FROM rooms

UNION ALL

-- ส่วนของการเงิน
SELECT 
    'FINANCE' as entity_type,
    id as internal_id,
    'TRAN-' || printf('%05d', id) as public_id_tag,
    item_name as reference_name,
    'Amount: ' || amount || ' (' || category || ')' as status_summary
FROM transactions;
