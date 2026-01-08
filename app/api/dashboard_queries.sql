-- ERP Analysis Dashboard View
-- ใช้สำหรับดึงข้อมูลสรุปภาพรวมโรงแรมแบบ ERP-Ready

-- 1. สรุปรายรับ-รายจ่ายรายเดือน
CREATE VIEW IF NOT EXISTS view_monthly_finance AS
SELECT 
    strftime('%Y-%m', date) as month,
    category,
    SUM(amount) as total_amount
FROM transactions
GROUP BY month, category;

-- 2. วิเคราะห์ลูกค้า VIP (AI Target)
CREATE VIEW IF NOT EXISTS view_vip_potential AS
SELECT 
    c.name,
    c.phone,
    COUNT(b.id) as total_bookings,
    c.customer_type
FROM customers c
LEFT JOIN bookings b ON c.id = b.customer_id
GROUP BY c.id
HAVING total_bookings > 3;

-- 3. ตรวจสอบสถานะสต็อกสินค้า (Inventory Alert)
CREATE VIEW IF NOT EXISTS view_inventory_alerts AS
SELECT 
    item_name,
    quantity,
    min_stock,
    CASE WHEN quantity <= min_stock THEN 'ORDER NOW' ELSE 'OK' END as status
FROM inventory;
