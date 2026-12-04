/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.20-13.1.2-MariaDB, for Linux (x86_64)
--
-- Host: localhost    Database: gym_db
-- ------------------------------------------------------
-- Server version	13.1.2-MariaDB

SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT;
SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS;
SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION;
SET NAMES utf8mb4;
SET @OLD_TIME_ZONE=@@TIME_ZONE;
SET TIME_ZONE='+00:00';
SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO';
/*M!100616 SET @OLD_NOTE_VERBOSITY=@@NOTE_VERBOSITY, NOTE_VERBOSITY=0 */;

--
-- Table structure for table `audit_log`
--

DROP TABLE IF EXISTS `audit_log`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `audit_log` (
  `log_id` int(11) NOT NULL AUTO_INCREMENT,
  `event_time` datetime NOT NULL DEFAULT current_timestamp(),
  `app_user` varchar(50) NOT NULL DEFAULT 'system',
  `action` varchar(40) NOT NULL,
  `table_name` varchar(30) NOT NULL,
  `record_id` int(11) DEFAULT NULL,
  `details` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`log_id`),
  KEY `idx_audit_log_time` (`event_time`),
  KEY `idx_audit_log_action` (`action`)
) ENGINE=InnoDB AUTO_INCREMENT=27 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;

--
-- Dumping data for table `audit_log`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `audit_log` WRITE;
ALTER TABLE `audit_log` DISABLE KEYS;
INSERT INTO `audit_log` VALUES
(25,'2026-11-21 23:37:45','system','DEMO_RESET','all',NULL,'Demo data loaded'),
(26,'2026-11-27 11:47:28','admin','PAYMENT_RECORDED','subscriptions',5015,'Johnathan Miller paid $59.99 (Credit Card) for Monthly Starter, valid 2027-09-22 to 2027-10-22');
ALTER TABLE `audit_log` ENABLE KEYS;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Table structure for table `members`
--

DROP TABLE IF EXISTS `members`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `members` (
  `member_id` int(11) NOT NULL AUTO_INCREMENT,
  `full_name` varchar(100) NOT NULL,
  `phone` varchar(20) NOT NULL,
  `email` varchar(120) NOT NULL,
  `gender` enum('Male','Female','Other') NOT NULL DEFAULT 'Male',
  `join_date` date NOT NULL,
  `emergency_contact_name` varchar(100) DEFAULT NULL,
  `emergency_contact_phone` varchar(20) DEFAULT NULL,
  `trainer_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`member_id`),
  UNIQUE KEY `uq_members_phone` (`phone`),
  KEY `idx_members_full_name` (`full_name`),
  KEY `fk_members_trainer` (`trainer_id`),
  CONSTRAINT `fk_members_trainer` FOREIGN KEY (`trainer_id`) REFERENCES `trainers` (`trainer_id`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=1011 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;

--
-- Dumping data for table `members`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `members` WRITE;
ALTER TABLE `members` DISABLE KEYS;
INSERT INTO `members` VALUES
(1001,'Johnathan Miller','+1-555-1101','j.miller@example.com','Male','2024-01-10','Laura Miller','+1-555-2101',101),
(1002,'Emily Watson','+1-555-1102','emily.w@example.com','Female','2024-02-15','Mark Watson','+1-555-2102',102),
(1003,'Michael Chang','+1-555-1103','mchang@example.com','Male','2024-03-01','Grace Chang','+1-555-2103',103),
(1004,'Sophia Rodriguez','+1-555-1104','sophia.r@example.com','Female','2024-04-12','Carlos Rodriguez','+1-555-2104',104),
(1005,'David Kim','+1-555-1105','dkim@example.com','Male','2024-05-20','Min-ji Kim','+1-555-2105',101),
(1006,'Chloe Bennett','+1-555-1106','chloe.b@example.com','Female','2024-06-18','Oliver Bennett','+1-555-2106',102),
(1007,'Robert Downey','+1-555-1107','rdowney@example.com','Male','2024-07-04',NULL,NULL,NULL),
(1008,'Amina Al-Mansoor','+1-555-1108','amina.m@example.com','Female','2024-08-11','Yusuf Al-Mansoor','+1-555-2108',104),
(1009,'Lucas Silva','+1-555-1109','lucas.s@example.com','Male','2024-09-02','Ana Silva','+1-555-2109',105),
(1010,'Grace Hopper','+1-555-1110','grace.h@example.com','Female','2024-09-25',NULL,NULL,NULL);
ALTER TABLE `members` ENABLE KEYS;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;
SET @saved_cs_client      = @@character_set_client;
SET @saved_cs_results     = @@character_set_results;
SET @saved_col_connection = @@collation_connection;
SET character_set_client  = utf8mb4;
SET character_set_results = utf8mb4;
SET collation_connection  = utf8mb4_0900_ai_ci;
SET @saved_sql_mode       = @@sql_mode;
SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION';
DELIMITER ;;
CREATE DEFINER=`gym_app`@`localhost` TRIGGER trg_members_after_insert
AFTER INSERT ON members
FOR EACH ROW
INSERT INTO audit_log (app_user, action, table_name, record_id, details)
VALUES (COALESCE(@app_user, 'system'), 'MEMBER_ADDED', 'members', NEW.member_id,
        CONCAT('Registered ', NEW.full_name, ' (', NEW.phone, ')'))
;;
DELIMITER ;
SET sql_mode              = @saved_sql_mode;
SET character_set_client  = @saved_cs_client;
SET character_set_results = @saved_cs_results;
SET collation_connection  = @saved_col_connection;
SET @saved_cs_client      = @@character_set_client;
SET @saved_cs_results     = @@character_set_results;
SET @saved_col_connection = @@collation_connection;
SET character_set_client  = utf8mb4;
SET character_set_results = utf8mb4;
SET collation_connection  = utf8mb4_0900_ai_ci;
SET @saved_sql_mode       = @@sql_mode;
SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION';
DELIMITER ;;
CREATE DEFINER=`gym_app`@`localhost` TRIGGER trg_members_after_update
AFTER UPDATE ON members
FOR EACH ROW
INSERT INTO audit_log (app_user, action, table_name, record_id, details)
VALUES (COALESCE(@app_user, 'system'), 'MEMBER_UPDATED', 'members', NEW.member_id,
        CONCAT('Updated ', NEW.full_name,
               IF(NOT (OLD.trainer_id <=> NEW.trainer_id), ' (trainer changed)', ''),
               IF(OLD.phone <> NEW.phone, CONCAT(' (phone ', OLD.phone, ' -> ', NEW.phone, ')'), '')))
;;
DELIMITER ;
SET sql_mode              = @saved_sql_mode;
SET character_set_client  = @saved_cs_client;
SET character_set_results = @saved_cs_results;
SET collation_connection  = @saved_col_connection;
SET @saved_cs_client      = @@character_set_client;
SET @saved_cs_results     = @@character_set_results;
SET @saved_col_connection = @@collation_connection;
SET character_set_client  = utf8mb4;
SET character_set_results = utf8mb4;
SET collation_connection  = utf8mb4_0900_ai_ci;
SET @saved_sql_mode       = @@sql_mode;
SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION';
DELIMITER ;;
CREATE DEFINER=`gym_app`@`localhost` TRIGGER trg_members_after_delete
AFTER DELETE ON members
FOR EACH ROW
INSERT INTO audit_log (app_user, action, table_name, record_id, details)
VALUES (COALESCE(@app_user, 'system'), 'MEMBER_DELETED', 'members', OLD.member_id,
        CONCAT('Deleted ', OLD.full_name, ' (', OLD.phone, ') and their payment history'))
;;
DELIMITER ;
SET sql_mode              = @saved_sql_mode;
SET character_set_client  = @saved_cs_client;
SET character_set_results = @saved_cs_results;
SET collation_connection  = @saved_col_connection;

--
-- Table structure for table `packages`
--

DROP TABLE IF EXISTS `packages`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `packages` (
  `package_id` int(11) NOT NULL AUTO_INCREMENT,
  `package_name` varchar(100) NOT NULL,
  `duration_days` int(11) NOT NULL,
  `fee` decimal(10,2) NOT NULL,
  `description` text DEFAULT NULL,
  PRIMARY KEY (`package_id`),
  UNIQUE KEY `uq_packages_name` (`package_name`),
  CONSTRAINT `chk_packages_duration` CHECK (`duration_days` > 0),
  CONSTRAINT `chk_packages_fee` CHECK (`fee` >= 0)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;

--
-- Dumping data for table `packages`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `packages` WRITE;
ALTER TABLE `packages` DISABLE KEYS;
INSERT INTO `packages` VALUES
(1,'Monthly Starter',30,59.99,'Standard 30-day gym floor access with basic cardio and weights.'),
(2,'Quarterly Pro',90,159.99,'90-day all-access membership including locker room and steam bath.'),
(3,'Semi-Annual Elite',180,289.99,'6 months full access with complimentary nutrition consultation.'),
(4,'Annual VIP Champion',365,499.99,'365 days unlimited 24/7 access, VIP lounge, guest passes, and towel service.'),
(5,'Student Flex 30',30,39.99,'Discounted 30-day access for active students with valid ID.');
ALTER TABLE `packages` ENABLE KEYS;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;
SET @saved_cs_client      = @@character_set_client;
SET @saved_cs_results     = @@character_set_results;
SET @saved_col_connection = @@collation_connection;
SET character_set_client  = utf8mb4;
SET character_set_results = utf8mb4;
SET collation_connection  = utf8mb4_0900_ai_ci;
SET @saved_sql_mode       = @@sql_mode;
SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION';
DELIMITER ;;
CREATE DEFINER=`gym_app`@`localhost` TRIGGER trg_packages_after_update
AFTER UPDATE ON packages
FOR EACH ROW
INSERT INTO audit_log (app_user, action, table_name, record_id, details)
SELECT COALESCE(@app_user, 'system'), 'PRICE_CHANGED', 'packages', NEW.package_id,
       CONCAT(NEW.package_name, ' fee ৳', FORMAT(OLD.fee, 2), ' -> ৳', FORMAT(NEW.fee, 2))
FROM DUAL
WHERE OLD.fee <> NEW.fee
;;
DELIMITER ;
SET sql_mode              = @saved_sql_mode;
SET character_set_client  = @saved_cs_client;
SET character_set_results = @saved_cs_results;
SET collation_connection  = @saved_col_connection;

--
-- Table structure for table `subscriptions`
--

DROP TABLE IF EXISTS `subscriptions`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `subscriptions` (
  `sub_id` int(11) NOT NULL AUTO_INCREMENT,
  `member_id` int(11) NOT NULL,
  `package_id` int(11) NOT NULL,
  `payment_date` date NOT NULL,
  `start_date` date NOT NULL,
  `end_date` date NOT NULL,
  `amount_paid` decimal(10,2) NOT NULL,
  `payment_method` enum('Cash','bKash','Nagad','Rocket','Card','Bank Transfer') NOT NULL,
  PRIMARY KEY (`sub_id`),
  KEY `idx_subscriptions_end_date` (`end_date`),
  KEY `idx_subscriptions_payment_date` (`payment_date`),
  KEY `fk_subscriptions_member` (`member_id`),
  KEY `fk_subscriptions_package` (`package_id`),
  CONSTRAINT `fk_subscriptions_member` FOREIGN KEY (`member_id`) REFERENCES `members` (`member_id`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `fk_subscriptions_package` FOREIGN KEY (`package_id`) REFERENCES `packages` (`package_id`) ON UPDATE CASCADE,
  CONSTRAINT `chk_subscriptions_amount` CHECK (`amount_paid` >= 0),
  CONSTRAINT `chk_subscriptions_dates` CHECK (`end_date` > `start_date`)
) ENGINE=InnoDB AUTO_INCREMENT=5016 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;

--
-- Dumping data for table `subscriptions`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `subscriptions` WRITE;
ALTER TABLE `subscriptions` DISABLE KEYS;
INSERT INTO `subscriptions` VALUES
(5001,1004,1,'2026-07-09','2026-07-09','2026-08-08',59.99,'Cash'),
(5002,1006,2,'2026-06-14','2026-06-14','2026-09-12',159.99,'Card'),
(5003,1005,1,'2026-08-13','2026-08-13','2026-09-12',59.99,'bKash'),
(5004,1003,1,'2026-07-26','2026-07-26','2026-08-25',59.99,'Card'),
(5005,1001,4,'2026-09-22','2026-09-22','2027-09-22',499.99,'Card'),
(5006,1002,1,'2026-10-26','2026-10-26','2026-11-25',59.99,'Card'),
(5007,1003,2,'2026-08-25','2026-08-25','2026-11-23',159.99,'Cash'),
(5008,1004,2,'2026-10-07','2026-10-07','2027-01-05',159.99,'Bank Transfer'),
(5009,1005,1,'2026-10-12','2026-10-12','2026-11-11',59.99,'Cash'),
(5010,1006,3,'2026-09-12','2026-09-12','2027-03-11',289.99,'Card'),
(5011,1007,5,'2026-09-27','2026-09-27','2026-10-27',39.99,'Card'),
(5012,1008,1,'2026-11-09','2026-11-09','2026-12-09',59.99,'bKash'),
(5013,1009,1,'2026-10-28','2026-10-28','2026-11-27',59.99,'Card'),
(5014,1010,4,'2026-07-29','2026-07-29','2027-07-29',499.99,'Bank Transfer'),
(5015,1001,1,'2026-11-27','2027-09-22','2027-10-22',59.99,'Card');
ALTER TABLE `subscriptions` ENABLE KEYS;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;
SET @saved_cs_client      = @@character_set_client;
SET @saved_cs_results     = @@character_set_results;
SET @saved_col_connection = @@collation_connection;
SET character_set_client  = utf8mb4;
SET character_set_results = utf8mb4;
SET collation_connection  = utf8mb4_0900_ai_ci;
SET @saved_sql_mode       = @@sql_mode;
SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION';
DELIMITER ;;
CREATE DEFINER=`gym_app`@`localhost` TRIGGER trg_subscriptions_after_insert
AFTER INSERT ON subscriptions
FOR EACH ROW
INSERT INTO audit_log (app_user, action, table_name, record_id, details)
VALUES (
    COALESCE(@app_user, 'system'), 'PAYMENT_RECORDED', 'subscriptions', NEW.sub_id,
    CONCAT(COALESCE((SELECT full_name FROM members WHERE member_id = NEW.member_id), CONCAT('Member #', NEW.member_id)),
           ' paid ৳', FORMAT(NEW.amount_paid, 2), ' (', NEW.payment_method, ') for ',
           COALESCE((SELECT package_name FROM packages WHERE package_id = NEW.package_id), CONCAT('plan #', NEW.package_id)),
           ', valid ', NEW.start_date, ' to ', NEW.end_date)
)
;;
DELIMITER ;
SET sql_mode              = @saved_sql_mode;
SET character_set_client  = @saved_cs_client;
SET character_set_results = @saved_cs_results;
SET collation_connection  = @saved_col_connection;
SET @saved_cs_client      = @@character_set_client;
SET @saved_cs_results     = @@character_set_results;
SET @saved_col_connection = @@collation_connection;
SET character_set_client  = utf8mb4;
SET character_set_results = utf8mb4;
SET collation_connection  = utf8mb4_0900_ai_ci;
SET @saved_sql_mode       = @@sql_mode;
SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION';
DELIMITER ;;
CREATE DEFINER=`gym_app`@`localhost` TRIGGER trg_subscriptions_after_delete
AFTER DELETE ON subscriptions
FOR EACH ROW
INSERT INTO audit_log (app_user, action, table_name, record_id, details)
VALUES (
    COALESCE(@app_user, 'system'), 'PAYMENT_VOIDED', 'subscriptions', OLD.sub_id,
    CONCAT('Voided ৳', FORMAT(OLD.amount_paid, 2), ' payment of ',
           COALESCE((SELECT full_name FROM members WHERE member_id = OLD.member_id), CONCAT('member #', OLD.member_id)),
           ' (', OLD.start_date, ' to ', OLD.end_date, ')')
)
;;
DELIMITER ;
SET sql_mode              = @saved_sql_mode;
SET character_set_client  = @saved_cs_client;
SET character_set_results = @saved_cs_results;
SET collation_connection  = @saved_col_connection;

--
-- Table structure for table `trainers`
--

DROP TABLE IF EXISTS `trainers`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `trainers` (
  `trainer_id` int(11) NOT NULL AUTO_INCREMENT,
  `full_name` varchar(100) NOT NULL,
  `phone` varchar(20) NOT NULL,
  `specialization` varchar(100) NOT NULL,
  `monthly_salary` decimal(10,2) NOT NULL,
  `hire_date` date NOT NULL,
  PRIMARY KEY (`trainer_id`),
  UNIQUE KEY `uq_trainers_phone` (`phone`),
  CONSTRAINT `chk_trainers_salary` CHECK (`monthly_salary` > 0)
) ENGINE=InnoDB AUTO_INCREMENT=106 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;

--
-- Dumping data for table `trainers`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `trainers` WRITE;
ALTER TABLE `trainers` DISABLE KEYS;
INSERT INTO `trainers` VALUES
(101,'Alex \'Titan\' Rivera','+1-555-0192','Strength & Bodybuilding',4500.00,'2023-01-15'),
(102,'Sarah Jenkins','+1-555-0144','HIIT & Cardio Conditioning',4200.00,'2023-03-20'),
(103,'Liam Chen','+1-555-0188','CrossFit & Mobility',4400.00,'2023-06-10'),
(104,'Priya Sharma','+1-555-0131','Yoga & Pilates',3900.00,'2023-08-01'),
(105,'Marcus Brody','+1-555-0177','Athletic Rehab & Powerlifting',4800.00,'2022-11-05');
ALTER TABLE `trainers` ENABLE KEYS;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;
SET @saved_cs_client      = @@character_set_client;
SET @saved_cs_results     = @@character_set_results;
SET @saved_col_connection = @@collation_connection;
SET character_set_client  = utf8mb4;
SET character_set_results = utf8mb4;
SET collation_connection  = utf8mb4_0900_ai_ci;
SET @saved_sql_mode       = @@sql_mode;
SET sql_mode              = 'STRICT_TRANS_TABLES,ERROR_FOR_DIVISION_BY_ZERO,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION';
DELIMITER ;;
CREATE DEFINER=`gym_app`@`localhost` TRIGGER trg_trainers_after_delete
AFTER DELETE ON trainers
FOR EACH ROW
INSERT INTO audit_log (app_user, action, table_name, record_id, details)
VALUES (COALESCE(@app_user, 'system'), 'TRAINER_DELETED', 'trainers', OLD.trainer_id,
        CONCAT('Removed trainer ', OLD.full_name, ' (', OLD.specialization, ')'))
;;
DELIMITER ;
SET sql_mode              = @saved_sql_mode;
SET character_set_client  = @saved_cs_client;
SET character_set_results = @saved_cs_results;
SET collation_connection  = @saved_col_connection;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE TABLE `users` (
  `user_id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) NOT NULL,
  `password_hash` char(64) NOT NULL,
  `role` enum('Admin','Manager','Staff') NOT NULL DEFAULT 'Staff',
  `full_name` varchar(100) NOT NULL,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `uq_users_username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
SET character_set_client = @saved_cs_client;

--
-- Dumping data for table `users`
--

SET @OLD_AUTOCOMMIT=@@AUTOCOMMIT, @@AUTOCOMMIT=0;
LOCK TABLES `users` WRITE;
ALTER TABLE `users` DISABLE KEYS;
INSERT INTO `users` VALUES
(1,'admin','240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9','Admin','Tanvir Ahmed'),
(2,'staff','10176e7b7b24d317acfcf8d2064cfd2f24e154f7b5a96603077d5ef813d6a6b6','Staff','Sumaiya Akter'),
(3,'manager','866485796cfa8d7c0cf7111640205b83076433547577511d81f8030ae99ecea5','Manager','Rakibul Hasan');
ALTER TABLE `users` ENABLE KEYS;
UNLOCK TABLES;
COMMIT;
SET AUTOCOMMIT=@OLD_AUTOCOMMIT;

--
-- Temporary table structure for view `v_latest_subscription`
--

DROP TABLE IF EXISTS `v_latest_subscription`;
DROP VIEW IF EXISTS `v_latest_subscription`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE VIEW `v_latest_subscription` AS SELECT
 NULL AS `sub_id`,
 NULL AS `member_id`,
 NULL AS `package_id`,
 NULL AS `payment_date`,
 NULL AS `start_date`,
 NULL AS `end_date`,
 NULL AS `amount_paid`,
 NULL AS `payment_method`;
SET character_set_client = @saved_cs_client;

--
-- Temporary table structure for view `v_member_overview`
--

DROP TABLE IF EXISTS `v_member_overview`;
DROP VIEW IF EXISTS `v_member_overview`;
SET @saved_cs_client     = @@character_set_client;
SET character_set_client = utf8mb4;
CREATE VIEW `v_member_overview` AS SELECT
 NULL AS `member_id`,
 NULL AS `full_name`,
 NULL AS `phone`,
 NULL AS `email`,
 NULL AS `gender`,
 NULL AS `join_date`,
 NULL AS `emergency_contact_name`,
 NULL AS `emergency_contact_phone`,
 NULL AS `trainer_id`,
 NULL AS `trainer_name`,
 NULL AS `latest_sub_id`,
 NULL AS `package_name`,
 NULL AS `sub_start`,
 NULL AS `sub_end`,
 NULL AS `amount_paid`,
 NULL AS `payment_method`,
 NULL AS `days_left`,
 NULL AS `status`;
SET character_set_client = @saved_cs_client;

--
-- Final view structure for view `v_latest_subscription`
--

DROP VIEW IF EXISTS `v_latest_subscription`;
SET @saved_cs_client          = @@character_set_client;
SET @saved_cs_results         = @@character_set_results;
SET @saved_col_connection     = @@collation_connection;
SET character_set_client      = utf8mb4;
SET character_set_results     = utf8mb4;
SET collation_connection      = utf8mb4_0900_ai_ci;
CREATE ALGORITHM=UNDEFINED DEFINER=`gym_app`@`localhost` SQL SECURITY DEFINER VIEW `v_latest_subscription` AS select `ranked`.`sub_id` AS `sub_id`,`ranked`.`member_id` AS `member_id`,`ranked`.`package_id` AS `package_id`,`ranked`.`payment_date` AS `payment_date`,`ranked`.`start_date` AS `start_date`,`ranked`.`end_date` AS `end_date`,`ranked`.`amount_paid` AS `amount_paid`,`ranked`.`payment_method` AS `payment_method` from (select `s`.`sub_id` AS `sub_id`,`s`.`member_id` AS `member_id`,`s`.`package_id` AS `package_id`,`s`.`payment_date` AS `payment_date`,`s`.`start_date` AS `start_date`,`s`.`end_date` AS `end_date`,`s`.`amount_paid` AS `amount_paid`,`s`.`payment_method` AS `payment_method`,row_number() over ( partition by `s`.`member_id` order by `s`.`end_date` desc,`s`.`sub_id` desc) AS `rn` from `subscriptions` `s`) `ranked` where `ranked`.`rn` = 1;
SET character_set_client      = @saved_cs_client;
SET character_set_results     = @saved_cs_results;
SET collation_connection      = @saved_col_connection;

--
-- Final view structure for view `v_member_overview`
--

DROP VIEW IF EXISTS `v_member_overview`;
SET @saved_cs_client          = @@character_set_client;
SET @saved_cs_results         = @@character_set_results;
SET @saved_col_connection     = @@collation_connection;
SET character_set_client      = utf8mb4;
SET character_set_results     = utf8mb4;
SET collation_connection      = utf8mb4_0900_ai_ci;
CREATE ALGORITHM=UNDEFINED DEFINER=`gym_app`@`localhost` SQL SECURITY DEFINER VIEW `v_member_overview` AS select `m`.`member_id` AS `member_id`,`m`.`full_name` AS `full_name`,`m`.`phone` AS `phone`,`m`.`email` AS `email`,`m`.`gender` AS `gender`,`m`.`join_date` AS `join_date`,`m`.`emergency_contact_name` AS `emergency_contact_name`,`m`.`emergency_contact_phone` AS `emergency_contact_phone`,`m`.`trainer_id` AS `trainer_id`,coalesce(`t`.`full_name`,'Unassigned') AS `trainer_name`,`ls`.`sub_id` AS `latest_sub_id`,coalesce(`p`.`package_name`,'No Subscription') AS `package_name`,`ls`.`start_date` AS `sub_start`,`ls`.`end_date` AS `sub_end`,coalesce(`ls`.`amount_paid`,0) AS `amount_paid`,`ls`.`payment_method` AS `payment_method`,to_days(`ls`.`end_date`) - to_days(curdate()) AS `days_left`,case when `ls`.`sub_id` is null then 'No Subscription' when to_days(`ls`.`end_date`) - to_days(curdate()) > 7 then 'Active' when to_days(`ls`.`end_date`) - to_days(curdate()) >= 0 then 'Expiring Soon' else 'Expired' end AS `status` from (((`members` `m` left join `trainers` `t` on(`t`.`trainer_id` = `m`.`trainer_id`)) left join `v_latest_subscription` `ls` on(`ls`.`member_id` = `m`.`member_id`)) left join `packages` `p` on(`p`.`package_id` = `ls`.`package_id`));
SET character_set_client      = @saved_cs_client;
SET character_set_results     = @saved_cs_results;
SET collation_connection      = @saved_col_connection;
SET TIME_ZONE=@OLD_TIME_ZONE;

SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;
SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT;
SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS;
SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION;
/*M!100616 SET NOTE_VERBOSITY=@OLD_NOTE_VERBOSITY */;

-- Dump completed on 2026-12-04 18:28:27
