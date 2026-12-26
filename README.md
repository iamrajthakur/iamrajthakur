<img src="assets/banner.svg" alt="A 16x2 LCD module reading: Raj Pratap Singh, Embedded Systems" width="100%" />

I'm Raj, a final-year Electronics & Communication Engineering student who writes firmware and builds the hardware it runs on. My main project so far is a voting machine that checks your fingerprint before it lets you vote.

**I'm looking for an entry-level embedded software or firmware role.** I graduate in June 2027, and [LinkedIn](https://www.linkedin.com/in/raj-pratap-singh-b255a73b2) is the best place to reach me.

## Latest work

<!-- latest:start -->
- **Jul 2026:** Finished [C Programming for Beginners](https://ude.my/UC-4f0b0181-b6f7-48a5-a453-3bdf4b541f02) on Udemy.
- **Jul 2026:** Finished [MATLAB Programming & Simulink](https://ude.my/UC-6ea57a2e-8c47-4661-9306-53ddd0aa6720) on Udemy.
- **Apr 2026:** Finished [VLSI Design](https://ude.my/UC-da4e853f-c043-4c7c-b965-026650f4d516) on Udemy.
- **Apr 2026:** Finished [AutoCAD for Electrical and Electronics](https://ude.my/UC-6af29d50-af84-446a-afa1-2d2c152e99a2) on Udemy.
- **Dec 2025:** Finished the [Complete Python Bootcamp](https://www.codewithharry.com/certificate/CWH-COMPLETE-PYTHON-BOOTCAMP-LEARN-PYTHON-FROM-SCRATCH-8VVGDCMU) from CodeWithHarry.
<!-- latest:end -->

## Projects

### Biometric electronic voting machine

Embedded C, Arduino, fingerprint sensor · November 2025

I took this from schematic to working prototype. Voters are enrolled in the fingerprint sensor, then matched over UART when they come to vote. The firmware runs the voting cycle as a state machine and refuses anyone who has already voted.

```mermaid
flowchart LR
    A[Wait for voter] --> B[Scan fingerprint]
    B --> C{Enrolled?}
    C -- No --> A
    C -- Yes --> D{Already voted?}
    D -- Yes --> A
    D -- No --> E[Press a vote button]
    E --> F[Save count to EEPROM]
    F --> A
```

- Counts are kept in EEPROM, so results survive a power cut.
- Button presses are debounced, so one press is one vote.
- A 16x2 LCD, a push-button matrix and a buzzer make up the voter's side.

### Short-video generator

Python · October 2025

A pipeline that turns text, images or raw clips into short videos for Reels and TikTok. It assembles the scenes, adds transitions and captions, and syncs the music.

### Distraction-free YouTube

JavaScript, HTML, CSS · August 2025

A browser interface that strips out recommendations, ads and extra UI, leaving just the video you came to learn from.

## What I work with

| | |
| :-- | :-- |
| **Languages** | Embedded C, C, Python, MySQL, HTML, CSS |
| **Hardware** | Arduino, 8051, ADC, timers, interrupts, PWM |
| **Protocols** | UART, I2C, SPI |
| **Tools** | Arduino IDE, MATLAB & Simulink, AutoCAD (Electrical & Electronics), Git |
| **Coursework** | Digital system design, microprocessors, VLSI, DSP, control systems, IoT |

## Education

**B.Tech, Electronics & Communication Engineering** (Advanced Communication Technology)<br>
Galgotias College of Engineering & Technology, Greater Noida · 2023 to 2027
