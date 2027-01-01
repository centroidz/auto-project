import { Controller, Get, Param } from '@nestjs/common';
import { GreetingService } from './greeting.service';

@Controller()
export class AppController {
  constructor(private readonly greetings: GreetingService) {}

  @Get()
  index() {
    return { service: '__APP_NAME__', example: '/api/v1/hello/world' };
  }

  @Get('health')
  health() {
    return { status: 'ok' };
  }

  @Get('api/v1/hello/:name')
  hello(@Param('name') name: string) {
    return { message: this.greetings.greet(name) };
  }
}
