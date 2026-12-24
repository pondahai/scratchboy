/***************************************************
  This is our GFX example for the Adafruit ILI9488 Breakout and Shield
  ----> http://www.adafruit.com/products/1651

  Check out the links above for our tutorials and wiring diagrams
  These displays use SPI to communicate, 4 or 5 pins are required to
  interface (RST is optional)
  Adafruit invests time and resources providing this open source code,
  please support Adafruit and open-source hardware by purchasing
  products from Adafruit!

  Written by Limor Fried/Ladyada for Adafruit Industries.
  MIT license, all text above must be included in any redistribution
 ****************************************************/


#include "SPI.h"
#include <Adafruit_GFX.h>
#include <ILI9488.h>

#include <TimerOne.h>
#include <MovingAverage.h>

MovingAverage<unsigned> test(10, 28);


//#define TFT_CS         PF6
//#define TFT_DC         PB6
//#define TFT_LED        PB7
//#define TFT_RST        PF7
#define TFT_FAKE_CS    7 // 7 is pseudo, 4 is real, for prevent blink v1.5
#define TFT_ACTURL_CS  4
#define TFT_DC         10
#define TFT_LED        5

#define TFT_RST        12
#define FAN            9 // v1.5
#define BUZZER         6

//
// A0, A1 for analog thumbstick
// A2, A3, A4, A5 are digital output goes to raspi gpio 6, 23, 0, 1

// Use hardware SPI (on Uno, #13, #12, #11) and the above for CS/DC
ILI9488 tft = ILI9488(TFT_FAKE_CS, TFT_DC, TFT_RST);

// If using the breakout, change pins as desired
//Adafruit_ILI9488 tft = Adafruit_ILI9488(TFT_CS, TFT_DC, TFT_MOSI, TFT_CLK, TFT_RST, TFT_MISO);

int state;
unsigned long start, start2;
unsigned long rasp_boot_waiting_start;
unsigned long temp_reading_delay_start;
int rasp_uart_response_counter = 0;
int now_temp,low_temp, old_temp;
int fan_pwm_value = 120;
int backlit_pwm_value = 255;
int cpu_temp;

void thumbstick_isr() {
  digitalWrite(A0,0);
  digitalWrite(A1,0);
  int analog0 = analogRead(A0);
  int analog1 = analogRead(A1);
  
//  Serial.print(analog0);
//  Serial.print("\t");
//  Serial.print(analog1);
//    Serial.println();

  if (analog0 < 409 ) { //(1024*0.4)) {
//    Serial.print("1");
    digitalWrite(A5,LOW);
    analogWrite(A5,0);
  }else{
//    Serial.print("0");
    digitalWrite(A5,HIGH);
  }
//  Serial.print(digitalRead(A5));
//  Serial.print("\t");
  if (analog0 > 819) { //(1024*0.8)) {
//    Serial.print("1");
    digitalWrite(A3,LOW);
    analogWrite(A3,0);
  }else{
//    Serial.print("0");
    digitalWrite(A3,HIGH);
  }
//  Serial.print(digitalRead(A3));
//  Serial.print("\t");
  if (analog1 < 409) { //(1024*0.4)) {
//    Serial.print("1");
    digitalWrite(A4,LOW);
    analogWrite(A4,0);
  }else{
//    Serial.print("0");
    digitalWrite(A4,HIGH);
  }
//  Serial.print(digitalRead(A4));
//  Serial.print("\t");
  if (analog1 > 819) { //(1024*0.8)) {
//    Serial.print("1");
    digitalWrite(A2,LOW);
    analogWrite(A2,0);
  }else{
//    Serial.print("0");
    digitalWrite(A2,HIGH);
  }
//  Serial.print(digitalRead(A2));
//  Serial.println();  
}
int GetTemp(void)
{
  // routine provided by TCWORLD in Sparkfun forums - thank you very much TCWORLD!
  // see here for details: http://forum.sparkfun.com/viewtopic.php?f=32&t=32433
  ADMUX = 0b11000111;                  // set the adc to compare the internal temp sensor against
  ADCSRB |= (1 << MUX5);               // the 2.56v internal reference (datasheet section 24.6)
  delay(5);                            // wait a moment for the adc to settle
//  sbi(ADCSRA, ADSC);                   // initiate the first conversion - this one is junk as per datasheet
  ADCSRA |= _BV(ADSC);  // Start the ADC
  
  while (bit_is_set(ADCSRA, ADSC));    // wait for the conversion to finish
  delay(5);                            // another little extra pause just in case
//  sbi(ADCSRA, ADSC);                   // initiate the second conversion - this is the good one
  ADCSRA |= _BV(ADSC);  // Start the ADC
  
  while (bit_is_set(ADCSRA, ADSC));    // wait for the conversion to finish
  byte low  = ADCL;                    // read the low byte
  byte high = ADCH;                    // read the high byte
  int temperature = (high << 8) | low;     // result is the absolute temperature in Kelvin * i think *
  temperature = temperature - 273;     // subtract 273 to get the degrees C
//  temperature = temperature * 18;      // times by 90 & divide by 5 (.1 precision without floats)
//  temperature = temperature + 320;     // then add 320 to get degrees F x 10
//  temperature = temperature / 10;      // then divide by 10 to get degrees F
  return temperature;
}

int isr_run_counter = 0;
int pwm_counter = 0;
void software_pwm_proc() {
  //
  if(pwm_counter > fan_pwm_value)
    digitalWrite(FAN,LOW);
  else
    digitalWrite(FAN,HIGH);
  //

  
  if(pwm_counter > backlit_pwm_value)
    digitalWrite(TFT_LED,LOW);
  else
    digitalWrite(TFT_LED,HIGH);

  //
  if(pwm_counter<255) pwm_counter++;
  else pwm_counter = 0;


  //
  if(isr_run_counter++ > 1000) {
    isr_run_counter = 0;
    thumbstick_isr();
    cpu_temp = GetTemp();
  }
  
}


void setup() {

  Serial.begin(115200);
  Serial1.begin(115200);

  digitalWrite(0, HIGH);
  digitalWrite(1, HIGH);
  pinMode(TFT_LED, OUTPUT);
  pinMode(TFT_ACTURL_CS, OUTPUT);
  digitalWrite(TFT_ACTURL_CS, LOW);
//  digitalWrite(TFT_LED, LOW);

  // buzzer
  for(int i=440;i<8000;i+=1000) {
    tone(BUZZER,i,33);
    delay(33);
  }
  
  // fan
  pinMode(FAN, OUTPUT);
  analogWrite(FAN,255);
  //delay(2000);
  analogWrite(FAN,fan_pwm_value);

  // cs
//  pinMode(A1, OUTPUT);
//  digitalWrite(A1, LOW); // force cs active
//  delay(33);

  tft.begin();
  tft.setRotation(3);

  // led
  pinMode(13, OUTPUT);
  digitalWrite(13, HIGH);
  delay(1000);

  // Timer1 init.
  Timer1.initialize( 33 ); 
  Timer1.attachInterrupt( software_pwm_proc ); 

  // backlight
  for (int i=10; i<=255; i+=5) {
    backlit_pwm_value = i;
//    for(int p=0; p<10; p++)
//    for(int j=0; j<255; j++) {
//      if (j <= i) {
//          digitalWrite(TFT_LED, HIGH);
//      }else{
//          digitalWrite(TFT_LED, LOW);
//      }
//    }
    analogWrite(TFT_LED, i);
    delay(9);
  }
  digitalWrite(TFT_LED, HIGH);
  
  
//  pinMode(TFT_RST, OUTPUT);
//  digitalWrite(TFT_RST, HIGH);
  

  
//  // read diagnostics (optional but can help debug problems)
//  uint8_t x = tft.readcommand8(ILI9488_RDMODE);
//  Serial.print("Display Power Mode: 0x"); Serial.println(x, HEX);
//  x = tft.readcommand8(ILI9488_RDMADCTL);
//  Serial.print("MADCTL Mode: 0x"); Serial.println(x, HEX);
//  x = tft.readcommand8(ILI9488_RDPIXFMT);
//  Serial.print("Pixel Format: 0x"); Serial.println(x, HEX);
//  x = tft.readcommand8(ILI9488_RDIMGFMT);
//  Serial.print("Image Format: 0x"); Serial.println(x, HEX);
//  x = tft.readcommand8(ILI9488_RDSELFDIAG);
//  Serial.print("Self Diagnostic: 0x"); Serial.println(x, HEX);
//
//  Serial.println(F("Benchmark                Time (microseconds)"));


}


void stateMachine() {

  if(state == 0) {
    //tft.fillScreen(ILI9488_BLACK);
    tft.fillRect(120, 80,  240, 160, ILI9488_BLACK);
    tft.setCursor(150, 120);
    tft.setTextSize(3);
    state = 1;
    rasp_boot_waiting_start = millis();
    temp_reading_delay_start = millis();
    low_temp = GetTemp();

  }else if (state == 1) {
  
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.print("S");
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.print("c");
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.print("r");
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.print("a");
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.print("t");
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.print("c");
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.print("h");
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.print("B");
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.print("o");
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.print("y");
  //  tft.drawImage(&gimp_image[2], 120, 80, gimp_image[0], gimp_image[1]);

    state = 2;
    start = millis();
  }else if (state == 2) {
    
    start2 = millis();
    state = 3;
  


  }else if (state == 3) {
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.setCursor(150, 180); tft.println(".");
    state = 4;
  }else if (state == 4) {
    if((millis() - start2) > 333L) state = 5;
    
  }else if (state == 5) {
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.setCursor(150, 180); tft.println("..");
    state = 6;
  }else if (state == 6) {
    if((millis() - start2) > 333L*2) state = 7;
    
  }else if (state == 7) {
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.setCursor(150, 180); tft.println("...");
    state = 8;
  }else if (state == 8) {
    if((millis() - start2) > 333L*3) state = 9;
    
  }else if (state == 9) {
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.setCursor(150, 180); tft.println("....");
    state = 10;
  }else if (state == 10) {    
    if((millis() - start2) > 333L*4) state = 11;
    
  }else if (state == 11) {
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.setCursor(150, 180); tft.println(".....");
    state = 12;
  }else if (state == 12) {
    if((millis() - start2) > 333L*5) state = 13;
    
  }else if (state == 13) {
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.setCursor(150, 180); tft.println("......");
    state = 14;
  }else if (state == 14) {
    if((millis() - start2) > 333L*6) state = 15;
    
  }else if (state == 15) {
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.setCursor(150, 180); tft.println(".......");
    state = 16;
  }else if (state == 16) {
    if((millis() - start2) > 333L*7) state = 17;
    
  }else if (state == 17) {
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.setCursor(150, 180); tft.println("........");
    state = 18;
  }else if (state == 18) {
    if((millis() - start2) > 333L*8) state = 19;
    
  }else if (state == 19) {
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.setCursor(150, 180); tft.println(".........");
    state = 20;
  }else if (state == 20) {
    if((millis() - start2) > 333L*9) state = 21;
    
  }else if (state == 21) {
    tft.setTextColor(random(5,31)*2048+random(6,63)*32+random(5,31)); tft.setCursor(150, 180); tft.println("..........");
    state = 22;
  }else if (state == 22) {
    if((millis() - start2) > 333L*10) state = 23;
    
  }else if (state == 23) {
    tft.fillRect(120, 180,  240, 30, ILI9488_BLACK);
    state = 24;    
  }else if (state == 24) {
    if((millis() - start) > 15000L) state = 25;
    else if((millis() - start2) > 333L*11) state = 2;
  }else if (state == 25) {
    SPI.end();
//    pinMode(PB1, INPUT);
//    pinMode(PB2, INPUT);
//    pinMode(PB3, INPUT);
//    pinMode(10, INPUT);
//    pinMode(11, INPUT);
    pinMode(A0, INPUT);
    pinMode(A1, INPUT);
    pinMode(16, OUTPUT); // force analog pin become digital pin
    pinMode(17, OUTPUT);
    pinMode(18, OUTPUT);
    pinMode(19, OUTPUT);
    
    digitalWrite(PB1, HIGH);
    digitalWrite(PB2, HIGH);
    digitalWrite(PB3, HIGH);
//    digitalWrite(10, LOW);
//    digitalWrite(11, LOW);
//    digitalWrite(A0, LOW);
//    digitalWrite(A1, LOW);
    digitalWrite(16, HIGH);  
    digitalWrite(17, HIGH);  
    digitalWrite(18, HIGH);  
    digitalWrite(19, HIGH);  

    // state machine halt.
  }else if (state == 26) {
    //tft.fillRect(120, 80,  240, 160, ILI9488_BLACK);
        
    tft.setTextColor(ILI9488_BLACK); tft.setCursor(150, 120); tft.print("ScratchBoy");
    tft.setTextColor(ILI9488_BLACK); tft.setCursor(150, 180); tft.println("..........");

    start2 = millis();
    state = 27;    
  }else if (state == 27) {
    tft.fillRect(220, 130,  9, 9, ILI9488_GREEN);
    tft.fillRect(230, 130,  9, 9, ILI9488_GREEN);
    tft.fillRect(220, 140,  9, 9, ILI9488_RED);
    tft.fillRect(230, 140,  9, 9, ILI9488_RED);
    tft.fillRect(215, 150,  9, 9, ILI9488_RED);
    tft.fillRect(225, 150,  9, 9, ILI9488_RED);
    tft.fillRect(235, 150,  9, 9, ILI9488_RED);
    tft.fillRect(220, 160,  9, 9, ILI9488_RED);
    tft.fillRect(230, 160,  9, 9, ILI9488_RED);
//    tft.fillRect(215, 160,  9, 9, ILI9488_RED);
    tft.setTextColor(ILI9488_WHITE);
    tft.setCursor(250, 140);
    tft.print("?");
    if((millis() - start2) > 1333L) start2 = millis(), state = 28;
  }else if (state == 28) {
    tft.fillRect(220, 130,  9, 9, ILI9488_BLACK);
    tft.fillRect(230, 130,  9, 9, ILI9488_BLACK);
    tft.fillRect(220, 140,  9, 9, ILI9488_BLACK);
    tft.fillRect(230, 140,  9, 9, ILI9488_BLACK);
    tft.fillRect(215, 150,  9, 9, ILI9488_BLACK);
    tft.fillRect(225, 150,  9, 9, ILI9488_BLACK);
    tft.fillRect(235, 150,  9, 9, ILI9488_BLACK);
    tft.fillRect(220, 160,  9, 9, ILI9488_BLACK);
    tft.fillRect(230, 160,  9, 9, ILI9488_BLACK);
//    tft.fillRect(215, 160,  9, 9, ILI9488_BLACK);
    tft.setTextColor(ILI9488_BLACK);
    tft.setCursor(250, 140);
    tft.print("?");
    if((millis() - start2) > 1000L) start2 = millis(), state = 27;
  }else if (state == 29) {
  }else if (state == 30) {
  }else if (state == 31) {
  }else if (state == 32) {
  }
}


unsigned int led_on_start;
char inBytes[8];
byte index = 0;

void loop(void) {
//  digitalWrite(13, HIGH);
//  delay(333);
//  digitalWrite(13, LOW);
//  delay(333);



  stateMachine();
//  Serial.println(state);
  
  if(state < 26) {
    if(millis() - rasp_boot_waiting_start > 8000L) {
      if(rasp_uart_response_counter < 100) {
//        Serial.println(rasp_boot_waiting_start);
//        Serial.println(rasp_uart_response_counter);
        state = 26;
      }
    }
  }
  
  if((millis() - led_on_start) > 33) digitalWrite(13, HIGH);

  // read temp and fan control
  if(1)
  if((millis() - temp_reading_delay_start) > 1200) {
    temp_reading_delay_start = millis();
    test.push(cpu_temp);
    now_temp = test.get();
//    Serial.println(now_temp,1);
    if(now_temp >= 10) {
      if (old_temp > now_temp) {
        low_temp = now_temp;
//        Serial.print("low temp:");
//        Serial.println(low_temp);
        if (fan_pwm_value > 10) {
          fan_pwm_value -= 1;
          //fan_pwm_value = 0;
//          analogWrite(FAN,fan_pwm_value);
//          analogWrite(FAN,187);
        }
//        Serial.print("fan pwm:");
//        Serial.println(fan_pwm_value);
      }
      if (old_temp < now_temp) {
        if ((fan_pwm_value + ((now_temp-old_temp)/10) + 1) < 255) {
          fan_pwm_value += ((now_temp-old_temp)/10) + 1;
          //fan_pwm_value = 128;
//          analogWrite(FAN,fan_pwm_value);
//          analogWrite(FAN,187);
        }else{
          fan_pwm_value = 255;
        }
//        Serial.print("fan pwm:");
//        Serial.println(fan_pwm_value);
      }
//      analogWrite(FAN,fan_pwm_value);
    }
    old_temp = now_temp;
    Serial.print(low_temp,DEC);
    Serial.print("\t");
    Serial.print(now_temp,DEC);
    Serial.print("\t");
    Serial.print(fan_pwm_value,DEC);
    Serial.println();
  }

//


  if(0)
  while (Serial.available()) {      // If anything comes in Serial (USB),
    Serial1.write(Serial.read());   // read it and send it out Serial1 (pins 0 & 1)
  }

  if(0)
  while (Serial1.available()) {     // If anything comes in Serial1 (pins 0 & 1)
    digitalWrite(13, LOW);
    led_on_start = millis();
    rasp_uart_response_counter++;
    int incomingByte = Serial1.read();
    //Serial.write(incomingByte);   // read it and send it out Serial (USB)
    Serial.print(incomingByte, HEX);
    if(index < 7) {
      inBytes[index] = incomingByte;
      index++;
      inBytes[index] = '\0';
      if(incomingByte == 0x0d) {
        index = 0;
        String inString = String(inBytes);
        inString.toLowerCase();
        Serial.print("\ncommand: " + inString + "\n");
        //
        if(inString.charAt(0) == '?') {
          if(inString.charAt(1) == 'f') {
            Serial.print("now fan_pwm_value:");
            Serial.println(fan_pwm_value);
          }
          if(inString.charAt(1) == 't') {
            Serial.println(now_temp);
          }
          if(inString.charAt(1) == 'l') {
            Serial.print("now backlit_pwm_value:");
            Serial.println(backlit_pwm_value);
          }
        }
        //
        if(inString.charAt(0) == '!') {
          if(inString.charAt(1) == 'f') {
            //Serial.println(inString.substring(2));
            int now_pwm = inString.substring(2).toInt();
            Serial.println("new fan_pwm_value:" + inString.substring(2));
            fan_pwm_value = now_pwm;
          }
          if(inString.charAt(1) == 'l') {
            int now_pwm = inString.substring(2).toInt();
            Serial.println("new backlit_pwm_value:" + inString.substring(2));
            backlit_pwm_value = now_pwm;
            //analogWrite(TFT_LED, backlit_pwm_value);
          }
        }
      }
    }else{
      index=0;
      inBytes[0]=0;
    }
  }

}



unsigned long testFillScreen() {
  unsigned long start = micros();
  tft.fillScreen(ILI9488_BLACK);
  tft.fillScreen(ILI9488_RED);
  tft.fillScreen(ILI9488_GREEN);
  tft.fillScreen(ILI9488_BLUE);
  tft.fillScreen(ILI9488_BLACK);
  return micros() - start;
}

unsigned long testText() {
  tft.fillScreen(ILI9488_BLACK);
  unsigned long start = micros();
  tft.setCursor(0, 0);
  tft.setTextColor(ILI9488_WHITE);  tft.setTextSize(1);
  tft.println("Hello World!");
  tft.setTextColor(ILI9488_YELLOW); tft.setTextSize(2);
  tft.println(1234.56);
  tft.setTextColor(ILI9488_RED);    tft.setTextSize(3);
  tft.println(0xDEADBEEF, HEX);
  tft.println();
  tft.setTextColor(ILI9488_GREEN);
  tft.setTextSize(5);
  tft.println("Groop");
  tft.setTextSize(2);
  tft.println("I implore thee,");
  tft.setTextSize(1);
  tft.println("my foonting turlingdromes.");
  tft.println("And hooptiously drangle me");
  tft.println("with crinkly bindlewurdles,");
  tft.println("Or I will rend thee");
  tft.println("in the gobberwarts");
  tft.println("with my blurglecruncheon,");
  tft.println("see if I don't!");
  return micros() - start;
}

unsigned long testLines(uint16_t color) {
  unsigned long start, t;
  int           x1, y1, x2, y2,
                w = tft.width(),
                h = tft.height();

  tft.fillScreen(ILI9488_BLACK);

  x1 = y1 = 0;
  y2    = h - 1;
  start = micros();
  for(x2=0; x2<w; x2+=6) tft.drawLine(x1, y1, x2, y2, color);
  x2    = w - 1;
  for(y2=0; y2<h; y2+=6) tft.drawLine(x1, y1, x2, y2, color);
  t     = micros() - start; // fillScreen doesn't count against timing

  tft.fillScreen(ILI9488_BLACK);

  x1    = w - 1;
  y1    = 0;
  y2    = h - 1;
  start = micros();
  for(x2=0; x2<w; x2+=6) tft.drawLine(x1, y1, x2, y2, color);
  x2    = 0;
  for(y2=0; y2<h; y2+=6) tft.drawLine(x1, y1, x2, y2, color);
  t    += micros() - start;

  tft.fillScreen(ILI9488_BLACK);

  x1    = 0;
  y1    = h - 1;
  y2    = 0;
  start = micros();
  for(x2=0; x2<w; x2+=6) tft.drawLine(x1, y1, x2, y2, color);
  x2    = w - 1;
  for(y2=0; y2<h; y2+=6) tft.drawLine(x1, y1, x2, y2, color);
  t    += micros() - start;

  tft.fillScreen(ILI9488_BLACK);

  x1    = w - 1;
  y1    = h - 1;
  y2    = 0;
  start = micros();
  for(x2=0; x2<w; x2+=6) tft.drawLine(x1, y1, x2, y2, color);
  x2    = 0;
  for(y2=0; y2<h; y2+=6) tft.drawLine(x1, y1, x2, y2, color);

  return micros() - start;
}

unsigned long testFastLines(uint16_t color1, uint16_t color2) {
  unsigned long start;
  int           x, y, w = tft.width(), h = tft.height();

  tft.fillScreen(ILI9488_BLACK);
  start = micros();
  for(y=0; y<h; y+=5) tft.drawFastHLine(0, y, w, color1);
  for(x=0; x<w; x+=5) tft.drawFastVLine(x, 0, h, color2);

  return micros() - start;
}

unsigned long testRects(uint16_t color) {
  unsigned long start;
  int           n, i, i2,
                cx = tft.width()  / 2,
                cy = tft.height() / 2;

  tft.fillScreen(ILI9488_BLACK);
  n     = min(tft.width(), tft.height());
  start = micros();
  for(i=2; i<n; i+=6) {
    i2 = i / 2;
    tft.drawRect(cx-i2, cy-i2, i, i, color);
  }

  return micros() - start;
}

unsigned long testFilledRects(uint16_t color1, uint16_t color2) {
  unsigned long start, t = 0;
  int           n, i, i2,
                cx = tft.width()  / 2 - 1,
                cy = tft.height() / 2 - 1;

  tft.fillScreen(ILI9488_BLACK);
  n = min(tft.width(), tft.height());
  for(i=n; i>0; i-=6) {
    i2    = i / 2;
    start = micros();
    tft.fillRect(cx-i2, cy-i2, i, i, color1);
    t    += micros() - start;
    // Outlines are not included in timing results
    tft.drawRect(cx-i2, cy-i2, i, i, color2);
  }

  return t;
}

unsigned long testFilledCircles(uint8_t radius, uint16_t color) {
  unsigned long start;
  int x, y, w = tft.width(), h = tft.height(), r2 = radius * 2;

  tft.fillScreen(ILI9488_BLACK);
  start = micros();
  for(x=radius; x<w; x+=r2) {
    for(y=radius; y<h; y+=r2) {
      tft.fillCircle(x, y, radius, color);
    }
  }

  return micros() - start;
}

unsigned long testCircles(uint8_t radius, uint16_t color) {
  unsigned long start;
  int           x, y, r2 = radius * 2,
                w = tft.width()  + radius,
                h = tft.height() + radius;

  // Screen is not cleared for this one -- this is
  // intentional and does not affect the reported time.
  start = micros();
  for(x=0; x<w; x+=r2) {
    for(y=0; y<h; y+=r2) {
      tft.drawCircle(x, y, radius, color);
    }
  }

  return micros() - start;
}

unsigned long testTriangles() {
  unsigned long start;
  int           n, i, cx = tft.width()  / 2 - 1,
                      cy = tft.height() / 2 - 1;

  tft.fillScreen(ILI9488_BLACK);
  n     = min(cx, cy);
  start = micros();
  for(i=0; i<n; i+=5) {
    tft.drawTriangle(
      cx    , cy - i, // peak
      cx - i, cy + i, // bottom left
      cx + i, cy + i, // bottom right
      tft.color565(0, 0, i));
  }

  return micros() - start;
}

unsigned long testFilledTriangles() {
  unsigned long start, t = 0;
  int           i, cx = tft.width()  / 2 - 1,
                   cy = tft.height() / 2 - 1;

  tft.fillScreen(ILI9488_BLACK);
  start = micros();
  for(i=min(cx,cy); i>10; i-=5) {
    start = micros();
    tft.fillTriangle(cx, cy - i, cx - i, cy + i, cx + i, cy + i,
      tft.color565(0, i, i));
    t += micros() - start;
    tft.drawTriangle(cx, cy - i, cx - i, cy + i, cx + i, cy + i,
      tft.color565(i, i, 0));
  }

  return t;
}

unsigned long testRoundRects() {
  unsigned long start;
  int           w, i, i2,
                cx = tft.width()  / 2 - 1,
                cy = tft.height() / 2 - 1;

  tft.fillScreen(ILI9488_BLACK);
  w     = min(tft.width(), tft.height());
  start = micros();
  for(i=0; i<w; i+=6) {
    i2 = i / 2;
    tft.drawRoundRect(cx-i2, cy-i2, i, i, i/8, tft.color565(i, 0, 0));
  }

  return micros() - start;
}

unsigned long testFilledRoundRects() {
  unsigned long start;
  int           i, i2,
                cx = tft.width()  / 2 - 1,
                cy = tft.height() / 2 - 1;

  tft.fillScreen(ILI9488_BLACK);
  start = micros();
  for(i=min(tft.width(), tft.height()); i>20; i-=6) {
    i2 = i / 2;
    tft.fillRoundRect(cx-i2, cy-i2, i, i, i/8, tft.color565(0, i, 0));
  }

  return micros() - start;
}
