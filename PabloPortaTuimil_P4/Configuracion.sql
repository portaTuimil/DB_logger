-- MySQL Workbench Forward Engineering

SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

-- -----------------------------------------------------
-- Schema scada_esp32
-- -----------------------------------------------------

-- -----------------------------------------------------
-- Schema scada_esp32
-- -----------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `scada_esp32` DEFAULT CHARACTER SET utf8 ;
USE `scada_esp32` ;

-- -----------------------------------------------------
-- Table `scada_esp32`.`ensayos`
-- -----------------------------------------------------
DROP TABLE IF EXISTS `scada_esp32`.`ensayos` ;

CREATE TABLE IF NOT EXISTS `scada_esp32`.`ensayos` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `codigo` VARCHAR(45) NOT NULL,
  `descripcion` VARCHAR(100) NULL,
  `origen` VARCHAR(45) NOT NULL,
  `inicio` DATETIME(1) NOT NULL,
  `fin` DATETIME(1) NULL,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `codigo_UNIQUE` (`codigo` ASC) VISIBLE)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Table `scada_esp32`.`muestras`
-- -----------------------------------------------------
DROP TABLE IF EXISTS `scada_esp32`.`muestras` ;

CREATE TABLE IF NOT EXISTS `scada_esp32`.`muestras` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `idEnsayo` INT NULL,
  `instante` DATETIME(1) NULL,
  `temperatura` FLOAT NULL,
  `humedad` FLOAT NULL,
  `potenciometro` FLOAT NULL,
  `intensidad` INT NULL,
  `pulsador` CHAR(1) NULL,
  `rojoRGB` INT NULL,
  `verdeRGB` INT NULL,
  `azulRGB` INT NULL,
  `intensidadRGB` INT NULL,
  `ledRojo` CHAR(1) NULL,
  PRIMARY KEY (`id`),
  INDEX `idensayos_idx` (`idEnsayo` ASC) VISIBLE,
  CONSTRAINT `idensayosmuestras`
    FOREIGN KEY (`idEnsayo`)
    REFERENCES `scada_esp32`.`ensayos` (`id`)
    ON DELETE CASCADE
    ON UPDATE NO ACTION)
ENGINE = InnoDB;


-- -----------------------------------------------------
-- Table `scada_esp32`.`alarmas`
-- -----------------------------------------------------
DROP TABLE IF EXISTS `scada_esp32`.`alarmas` ;

CREATE TABLE IF NOT EXISTS `scada_esp32`.`alarmas` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `idEnsayo` INT NULL,
  `instante` DATETIME(6) NULL,
  `descripcion` VARCHAR(100) NULL,
  PRIMARY KEY (`id`),
  INDEX `idensayo_idx` (`idEnsayo` ASC) VISIBLE,
  CONSTRAINT `idensayoalarmas`
    FOREIGN KEY (`idEnsayo`)
    REFERENCES `scada_esp32`.`ensayos` (`id`)
    ON DELETE CASCADE
    ON UPDATE NO ACTION)
ENGINE = InnoDB;


SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;
